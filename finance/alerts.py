from django.db.models import Sum
from datetime import date, timedelta

from .models import Budget, Notification, RecurringPayment, Transaction



def budget_spent(budget):
    """مجموع المصروف لهذه الميزانية (نفس منطق BudgetSerializer)."""
    qs = Transaction.objects.filter(
        user=budget.user,
        type='expense',
        date__year=budget.month.year,
        date__month=budget.month.month,
    )
    if budget.category_id:
        qs = qs.filter(category_id=budget.category_id)
    return qs.aggregate(total=Sum('amount'))['total'] or 0


def check_budget_alerts(user, year, month):
    """ينشئ إشعارات 80% و100% لميزانيات المستخدم في ذلك الشهر. يرجع عدد الإشعارات الجديدة."""
    budgets = Budget.objects.filter(
        user=user, month__year=year, month__month=month
    ).select_related('category')
    created = 0
    for budget in budgets:
        if budget.amount <= 0:
            continue
        percentage = float(budget_spent(budget)) / float(budget.amount) * 100
        name = budget.category.name_fr if budget.category else 'global'
        period = f'{year}-{month:02d}'

        levels = []
        if percentage >= 100:
            levels.append(('budget_100', 'Budget dépassé'))
        if percentage >= 80:
            levels.append(('budget_80', 'Budget presque atteint'))

        for kind, title in levels:
            _, is_new = Notification.objects.get_or_create(
                user=user,
                dedupe_key=f'{kind}:{budget.id}:{period}',
                defaults={
                    'kind': kind,
                    'title': title,
                    'message': (
                        f'Budget {name} ({period}) : '
                        f'{percentage:.0f}% consommé.'
                    ),
                },
            )
            if is_new:
                created += 1
    return created


def check_due_payment_reminders(today=None, days_ahead=1):
    """ينشئ إشعار تذكير للدفعات النشطة التي موعدها بعد days_ahead أيام."""
    today = today or date.today()
    target = today + timedelta(days=days_ahead)
    payments = RecurringPayment.objects.filter(
        is_active=True, next_due_date=target
    )
    created = 0
    for p in payments:
        _, is_new = Notification.objects.get_or_create(
            user=p.user,
            dedupe_key=f'payment_due:{p.id}:{target.isoformat()}',
            defaults={
                'kind': 'payment_due',
                'title': 'Échéance proche',
                'message': (
                    f'{p.label} : {p.amount} DZD prévu le '
                    f'{target.isoformat()}.'
                ),
            },
        )
        if is_new:
            created += 1
    return created
