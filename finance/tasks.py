from celery import shared_task

from .recurring import process_due_payments


@shared_task
def process_recurring_payments():
    return process_due_payments()
