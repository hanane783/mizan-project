

from celery import shared_task

from .alerts import check_due_payment_reminders
from .recurring import process_due_payments


@shared_task
def send_payment_reminders():
    return check_due_payment_reminders()

@shared_task
def process_recurring_payments():
    return process_due_payments()
