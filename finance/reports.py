from datetime import date
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Transaction


def parse_month(value):
    """يحوّل '2026-12' أو '2026-12-15' إلى (سنة، شهر). الافتراضي: الشهر الحالي."""
    if value:
        try:
            year, month = int(value[:4]), int(value[5:7])
            date(year, month, 1)
            return year, month
        except (ValueError, IndexError):
            pass
    today = date.today()
    return today.year, today.month


class ReportSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter('month', str, description='YYYY-MM'),
        ],
    )
    def get(self, request):
        year, month = parse_month(request.query_params.get('month'))
        transactions = Transaction.objects.filter(
            user=request.user, date__year=year, date__month=month
        )
        income = transactions.filter(type='income').aggregate(
            total=Sum('amount')
        )['total'] or 0
        expense = transactions.filter(type='expense').aggregate(
            total=Sum('amount')
        )['total'] or 0
        return Response({
            'month': f'{year}-{month:02d}',
            'income': income,
            'expense': expense,
            'net': income - expense,
        })


class ReportByCategoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter('month', str, description='YYYY-MM'),
        ],
    )
    def get(self, request):
        year, month = parse_month(request.query_params.get('month'))
        rows = (
            Transaction.objects.filter(
                user=request.user,
                type='expense',
                date__year=year,
                date__month=month,
            )
            .values('category', 'category__name_ar', 'category__name_fr')
            .annotate(total=Sum('amount'), count=Count('id'))
            .order_by('-total')
        )
        grand_total = sum(r['total'] for r in rows)
        data = [
            {
                'category_id': r['category'],
                'name_ar': r['category__name_ar'] or 'بدون فئة',
                'name_fr': r['category__name_fr'] or 'Sans catégorie',
                'total': r['total'],
                'count': r['count'],
                'percentage': round(float(r['total']) / float(grand_total) * 100, 1),
            }
            for r in rows
        ]
        return Response({
            'month': f'{year}-{month:02d}',
            'total_expense': grand_total,
            'categories': data,
        })



class ReportEvolutionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter('months', int, description='Nombre de mois (défaut 6, max 12)'),
        ],
    )
    def get(self, request):
        try:
            n = int(request.query_params.get('months', 6))
        except ValueError:
            n = 6
        n = max(1, min(n, 12))

        # قائمة آخر n أشهر (الأقدم أولاً)
        today = date.today()
        year, month = today.year, today.month
        months = []
        for _ in range(n):
            months.append((year, month))
            month -= 1
            if month == 0:
                month, year = 12, year - 1
        months.reverse()

        start = date(months[0][0], months[0][1], 1)
        rows = (
            Transaction.objects.filter(user=request.user, date__gte=start)
            .annotate(m=TruncMonth('date'))
            .values('m')
            .annotate(
                income=Sum('amount', filter=Q(type='income')),
                expense=Sum('amount', filter=Q(type='expense')),
            )
        )
        by_month = {
            (r['m'].year, r['m'].month): r for r in rows
        }

        data = []
        for y, m in months:
            r = by_month.get((y, m))
            income = (r['income'] if r else 0) or 0
            expense = (r['expense'] if r else 0) or 0
            data.append({
                'month': f'{y}-{m:02d}',
                'income': income,
                'expense': expense,
                'net': income - expense,
            })
        return Response({'months': data})
