from datetime import date, timedelta

from dateutil.relativedelta import relativedelta
from django.db import transaction as db_transaction

from .models import RecurringPayment, Transaction


def next_date(current, frequency):
    """يحسب الموعد التالي بعد current حسب التكرار."""
    if frequency == 'weekly':
        return current + timedelta(weeks=1)
    if frequency == 'monthly':
        return current + relativedelta(months=1)
    if frequency == 'yearly':
        return current + relativedelta(years=1)
    raise ValueError(f'Fréquence inconnue: {frequency}')


def process_due_payments(today=None):
    """ينشئ معاملات لكل الدفعات النشطة اللي حان موعدها. يرجع عدد المعاملات المنشأة."""
    today = today or date.today()
    due = RecurringPayment.objects.filter(
        is_active=True, next_due_date__lte=today
    )
    created = 0
    for payment in due:
        with db_transaction.atomic():
            # لو الدفعة متأخرة عدة دورات، ننشئ معاملة لكل دورة فاتت
            while payment.next_due_date <= today:
                Transaction.objects.create(
                    user=payment.user,
                    wallet=payment.wallet,
                    category=payment.category,
                    type=payment.type,
                    amount=payment.amount,
                    label=payment.label,
                    date=payment.next_due_date,
                )
                payment.next_due_date = next_date(
                    payment.next_due_date, payment.frequency
                )
                created += 1
            payment.save(update_fields=['next_due_date'])
    return created
