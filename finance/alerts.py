from django.db.models import Sum

from .models import Budget, Notification, Transaction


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
