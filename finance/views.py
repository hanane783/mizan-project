
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.pagination import PageNumberPagination

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .alerts import check_budget_alerts


from .models import (
    Budget,
    Category,
    Contribution,
    Notification,
    RecurringPayment,
    SavingsGoal,
    Transaction,
    Wallet,
)
from .serializers import (
    BudgetSerializer,
    CategorySerializer,
    ContributionSerializer,
    NotificationSerializer,
    RecurringPaymentSerializer,
    SavingsGoalSerializer,
    TransactionSerializer,
    WalletSerializer,
)


class WalletListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=WalletSerializer(many=True))
    def get(self, request):
        wallets = Wallet.objects.filter(user=request.user)
        serializer = WalletSerializer(wallets, many=True)
        return Response(serializer.data)

    @extend_schema(request=WalletSerializer, responses={201: WalletSerializer})
    def post(self, request):
        serializer = WalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WalletDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_wallet(self, request, pk):
        return get_object_or_404(Wallet, pk=pk, user=request.user)

    @extend_schema(responses=WalletSerializer)
    def get(self, request, pk):
        wallet = self.get_wallet(request, pk)
        return Response(WalletSerializer(wallet).data)

    @extend_schema(request=WalletSerializer, responses=WalletSerializer)
    def patch(self, request, pk):
        wallet = self.get_wallet(request, pk)
        serializer = WalletSerializer(wallet, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        wallet = self.get_wallet(request, pk)
        wallet.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
class CategoryListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=CategorySerializer(many=True))
    def get(self, request):
        categories = Category.objects.filter(
            Q(user__isnull=True) | Q(user=request.user)
        )
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    @extend_schema(request=CategorySerializer, responses={201: CategorySerializer})
    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CategoryDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_category(self, request, pk):
        return get_object_or_404(Category, pk=pk, user=request.user)

    @extend_schema(request=CategorySerializer, responses=CategorySerializer)
    def patch(self, request, pk):
        category = self.get_category(request, pk)
        serializer = CategorySerializer(category, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        category = self.get_category(request, pk)
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class TransactionPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class TransactionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter('type', str, description='income ou expense'),
            OpenApiParameter('wallet', int, description='ID du portefeuille'),
            OpenApiParameter('category', int, description='ID de la catégorie'),
            OpenApiParameter('date_from', str, description='YYYY-MM-DD'),
            OpenApiParameter('date_to', str, description='YYYY-MM-DD'),
            OpenApiParameter('search', str, description='Recherche dans le libellé'),
            OpenApiParameter('page', int, description='Numéro de page'),
            OpenApiParameter('page_size', int, description='Taille de page (max 100)'),
        ],
        responses=TransactionSerializer(many=True),
    )
    def get(self, request):
        transactions = Transaction.objects.filter(user=request.user)
        params = request.query_params

        if params.get('type'):
            transactions = transactions.filter(type=params['type'])
        if params.get('wallet'):
            transactions = transactions.filter(wallet_id=params['wallet'])
        if params.get('category'):
            transactions = transactions.filter(category_id=params['category'])
        if params.get('date_from'):
            transactions = transactions.filter(date__gte=params['date_from'])
        if params.get('date_to'):
            transactions = transactions.filter(date__lte=params['date_to'])
        if params.get('search'):
            transactions = transactions.filter(label__icontains=params['search'])

    
        transactions = transactions.order_by('-date', '-id')
        paginator = TransactionPagination()
        page = paginator.paginate_queryset(transactions, request)
        serializer = TransactionSerializer(
            page, many=True, context={'request': request}
        )
        return paginator.get_paginated_response(serializer.data)



    @extend_schema(
        request=TransactionSerializer, responses={201: TransactionSerializer}
    )
    def post(self, request):
        serializer = TransactionSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        transaction = serializer.save(user=request.user)
        if transaction.type == 'expense':
            check_budget_alerts(
                request.user, transaction.date.year, transaction.date.month
            )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class TransactionDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_transaction(self, request, pk):
        return get_object_or_404(Transaction, pk=pk, user=request.user)

    @extend_schema(responses=TransactionSerializer)
    def get(self, request, pk):
        transaction = self.get_transaction(request, pk)
        return Response(
            TransactionSerializer(transaction, context={'request': request}).data
        )

    @extend_schema(request=TransactionSerializer, responses=TransactionSerializer)
    def patch(self, request, pk):
        transaction = self.get_transaction(request, pk)
        serializer = TransactionSerializer(
            transaction,
            data=request.data,
            partial=True,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True) 
        transaction = serializer.save()
        if transaction.type == 'expense':
            check_budget_alerts(
                request.user, transaction.date.year, transaction.date.month
            )
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        transaction = self.get_transaction(request, pk)
        transaction.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



class BudgetListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter('month', str, description='YYYY-MM-DD (n\'importe quel jour du mois)'),
        ],
        responses=BudgetSerializer(many=True),
    )
    def get(self, request):
        budgets = Budget.objects.filter(user=request.user)
        month = request.query_params.get('month')
        if month:
            budgets = budgets.filter(month=month[:7] + '-01')
        budgets = budgets.order_by('-month', 'id')
        serializer = BudgetSerializer(
            budgets, many=True, context={'request': request}
        )
        return Response(serializer.data)

    @extend_schema(request=BudgetSerializer, responses={201: BudgetSerializer})
    def post(self, request):
        serializer = BudgetSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)



class BudgetDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_budget(self, request, pk):
        return get_object_or_404(Budget, pk=pk, user=request.user)

    @extend_schema(responses=BudgetSerializer)
    def get(self, request, pk):
        budget = self.get_budget(request, pk)
        serializer = BudgetSerializer(budget, context={'request': request})
        return Response(serializer.data)

    @extend_schema(request=BudgetSerializer, responses=BudgetSerializer)
    def patch(self, request, pk):
        budget = self.get_budget(request, pk)
        serializer = BudgetSerializer(
            budget,
            data=request.data,
            partial=True,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        budget = self.get_budget(request, pk)
        budget.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



class RecurringPaymentListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=RecurringPaymentSerializer(many=True))
    def get(self, request):
        items = RecurringPayment.objects.filter(
            user=request.user
        ).order_by('next_due_date', 'id')
        serializer = RecurringPaymentSerializer(
            items, many=True, context={'request': request}
        )
        return Response(serializer.data)

    @extend_schema(
        request=RecurringPaymentSerializer,
        responses={201: RecurringPaymentSerializer},
    )
    def post(self, request):
        serializer = RecurringPaymentSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RecurringPaymentDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_item(self, request, pk):
        return get_object_or_404(RecurringPayment, pk=pk, user=request.user)

    @extend_schema(responses=RecurringPaymentSerializer)
    def get(self, request, pk):
        item = self.get_item(request, pk)
        return Response(
            RecurringPaymentSerializer(item, context={'request': request}).data
        )

    @extend_schema(
        request=RecurringPaymentSerializer, responses=RecurringPaymentSerializer
    )
    def patch(self, request, pk):
        item = self.get_item(request, pk)
        serializer = RecurringPaymentSerializer(
            item, data=request.data, partial=True, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        item = self.get_item(request, pk)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)




class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter('unread', bool, description='true = non lues seulement'),
        ],
        responses=NotificationSerializer(many=True),
    )
    def get(self, request):
        items = Notification.objects.filter(user=request.user)
        if request.query_params.get('unread') == 'true':
            items = items.filter(is_read=False)
        serializer = NotificationSerializer(items, many=True)
        return Response(serializer.data)


class NotificationDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=NotificationSerializer, responses=NotificationSerializer)
    def patch(self, request, pk):
        item = get_object_or_404(Notification, pk=pk, user=request.user)
        serializer = NotificationSerializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class NotificationReadAllView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=None, responses={200: None})
    def post(self, request):
        updated = Notification.objects.filter(
            user=request.user, is_read=False
        ).update(is_read=True)
        return Response({'updated': updated})



class SavingsGoalListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=SavingsGoalSerializer(many=True))
    def get(self, request):
        goals = SavingsGoal.objects.filter(user=request.user).order_by('target_date')
        return Response(SavingsGoalSerializer(goals, many=True).data)

    @extend_schema(request=SavingsGoalSerializer, responses={201: SavingsGoalSerializer})
    def post(self, request):
        serializer = SavingsGoalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SavingsGoalDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_goal(self, request, pk):
        return get_object_or_404(SavingsGoal, pk=pk, user=request.user)

    @extend_schema(responses=SavingsGoalSerializer)
    def get(self, request, pk):
        return Response(SavingsGoalSerializer(self.get_goal(request, pk)).data)

    @extend_schema(request=SavingsGoalSerializer, responses=SavingsGoalSerializer)
    def patch(self, request, pk):
        goal = self.get_goal(request, pk)
        serializer = SavingsGoalSerializer(goal, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        self.get_goal(request, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ContributionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=ContributionSerializer(many=True))
    def get(self, request, pk):
        goal = get_object_or_404(SavingsGoal, pk=pk, user=request.user)
        items = goal.contributions.order_by('-date', '-id')
        return Response(ContributionSerializer(items, many=True).data)

    @extend_schema(request=ContributionSerializer, responses={201: ContributionSerializer})
    def post(self, request, pk):
        goal = get_object_or_404(SavingsGoal, pk=pk, user=request.user)
        serializer = ContributionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(goal=goal)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ContributionDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={204: None})
    def delete(self, request, pk, contribution_id):
        goal = get_object_or_404(SavingsGoal, pk=pk, user=request.user)
        item = get_object_or_404(Contribution, pk=contribution_id, goal=goal)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
