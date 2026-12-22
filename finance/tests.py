from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .alerts import check_due_payment_reminders

from users.models import User

from .models import Category, Transaction, Wallet,Contribution, SavingsGoal
from datetime import date

from .models import RecurringPayment
from .recurring import next_date, process_due_payments
from .alerts import check_budget_alerts
from .models import Notification

class FinanceTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='hanane', email='h@example.com', password='Mizan@2026test'
        )
        self.other = User.objects.create_user(
            username='other', email='o@example.com', password='Mizan@2026test'
        )
        self.client.force_authenticate(user=self.user)

    def test_create_wallet(self):
        response = self.client.post(reverse('wallet-list'), {
            'name': 'Espèces', 'type': 'cash', 'initial_balance': '10000',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Wallet.objects.get().user, self.user)

    def test_wallet_balance(self):
        wallet = Wallet.objects.create(
            user=self.user, name='Cash', type='cash', initial_balance=10000
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=500, label='Yassir', date='2026-12-21',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='income',
            amount=2000, label='Salaire', date='2026-12-21',
        )
        response = self.client.get(reverse('wallet-detail', args=[wallet.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data['balance']), 11500.0)

    def test_cannot_see_other_user_wallet(self):
        wallet = Wallet.objects.create(
            user=self.other, name='Secret', type='bank', initial_balance=1
        )
        response = self.client.get(reverse('wallet-detail', args=[wallet.id]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_categories_list_default_and_own(self):
        Category.objects.create(name_ar='نقل', name_fr='Transport')
        Category.objects.create(user=self.user, name_ar='ترفيه', name_fr='Loisirs')
        Category.objects.create(user=self.other, name_ar='س', name_fr='Autre')
        response = self.client.get(reverse('category-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_cannot_delete_default_category(self):
        cat = Category.objects.create(name_ar='نقل', name_fr='Transport')
        response = self.client.delete(reverse('category-detail', args=[cat.id]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_negative_initial_balance_rejected(self):
        response = self.client.post(reverse('wallet-list'), {
            'name': 'Neg', 'type': 'cash', 'initial_balance': '-100',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def make_wallet(self, user=None):
        return Wallet.objects.create(
            user=user or self.user, name='Cash', type='cash', initial_balance=1000
        )

    def test_create_transaction(self):
        wallet = self.make_wallet()
        response = self.client.post(reverse('transaction-list'), {
            'wallet': wallet.id, 'type': 'expense', 'amount': '500',
            'label': 'Yassir', 'date': '2026-12-21',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Transaction.objects.get().user, self.user)

    def test_cannot_use_other_user_wallet(self):
        wallet = self.make_wallet(user=self.other)
        response = self.client.post(reverse('transaction-list'), {
            'wallet': wallet.id, 'type': 'expense', 'amount': '500',
            'label': 'Hack', 'date': '2026-12-21',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_negative_amount_rejected(self):
        wallet = self.make_wallet()
        response = self.client.post(reverse('transaction-list'), {
            'wallet': wallet.id, 'type': 'expense', 'amount': '-5',
            'label': 'X', 'date': '2026-12-21',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_and_search(self):
        wallet = self.make_wallet()
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=500, label='Yassir', date='2026-12-20',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='income',
            amount=2000, label='Salaire', date='2026-12-21',
        )
        url = reverse('transaction-list')
        r = self.client.get(url, {'type': 'expense'})
        self.assertEqual(r.data['count'], 1)
        r = self.client.get(url, {'search': 'sal'})
        self.assertEqual(r.data['count'], 1)
        r = self.client.get(url, {'date_from': '2026-12-21'})
        self.assertEqual(r.data['count'], 1)

    def test_pagination(self):
        wallet = self.make_wallet()
        for i in range(3):
            Transaction.objects.create(
                user=self.user, wallet=wallet, type='expense',
                amount=10, label=f'T{i}', date='2026-12-21',
            )
        r = self.client.get(reverse('transaction-list'), {'page_size': 2})
        self.assertEqual(r.data['count'], 3)
        self.assertEqual(len(r.data['results']), 2)
        self.assertIsNotNone(r.data['next'])

    def test_update_and_delete_transaction(self):
        wallet = self.make_wallet()
        t = Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=100, label='A', date='2026-12-21',
        )
        url = reverse('transaction-detail', args=[t.id])
        r = self.client.patch(url, {'amount': '700'})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data['amount']), 700.0)
        r = self.client.delete(url)
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_access_other_user_transaction(self):
        wallet = self.make_wallet(user=self.other)
        t = Transaction.objects.create(
            user=self.other, wallet=wallet, type='expense',
            amount=100, label='A', date='2026-12-21',
        )
        r = self.client.get(reverse('transaction-detail', args=[t.id]))
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)



    def test_create_general_budget_normalizes_month(self):
        response = self.client.post(reverse('budget-list'), {
            'amount': '20000', 'month': '2026-12-15',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['month'], '2026-12-01')

    def test_budget_spent_remaining_percentage(self):
        wallet = self.make_wallet()
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=500, label='Yassir', date='2026-12-10',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='income',
            amount=3000, label='Salaire', date='2026-12-11',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=999, label='Autre mois', date='2026-11-10',
        )
        r = self.client.post(reverse('budget-list'), {
            'amount': '1000', 'month': '2026-12-01',
        })
        self.assertEqual(float(r.data['spent']), 500.0)
        self.assertEqual(float(r.data['remaining']), 500.0)
        self.assertEqual(r.data['percentage'], 50.0)

    def test_category_budget_counts_only_that_category(self):
        wallet = self.make_wallet()
        cat = Category.objects.create(name_ar='نقل', name_fr='Transport')
        other_cat = Category.objects.create(name_ar='طعام', name_fr='Alim')
        Transaction.objects.create(
            user=self.user, wallet=wallet, category=cat, type='expense',
            amount=300, label='Bus', date='2026-12-10',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, category=other_cat, type='expense',
            amount=700, label='Pain', date='2026-12-10',
        )
        r = self.client.post(reverse('budget-list'), {
            'category': cat.id, 'amount': '1000', 'month': '2026-12-01',
        })
        self.assertEqual(float(r.data['spent']), 300.0)

    def test_budget_negative_amount_rejected(self):
        r = self.client.post(reverse('budget-list'), {
            'amount': '-5', 'month': '2026-12-01',
        })
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cannot_use_other_user_category(self):
        cat = Category.objects.create(
            user=self.other, name_ar='س', name_fr='Secret'
        )
        r = self.client.post(reverse('budget-list'), {
            'category': cat.id, 'amount': '1000', 'month': '2026-12-01',
        })
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_budget_month_filter(self):
        self.client.post(reverse('budget-list'), {
            'amount': '1000', 'month': '2026-12-01',
        })
        self.client.post(reverse('budget-list'), {
            'amount': '1000', 'month': '2026-11-01',
        })
        r = self.client.get(reverse('budget-list'), {'month': '2026-12-15'})
        self.assertEqual(len(r.data), 1)

    def test_budget_update_delete_and_isolation(self):
        r = self.client.post(reverse('budget-list'), {
            'amount': '1000', 'month': '2026-12-01',
        })
        url = reverse('budget-detail', args=[r.data['id']])
        r = self.client.patch(url, {'amount': '2000'})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data['amount']), 2000.0)
        self.assertEqual(
            self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT
        )

    def test_cannot_access_other_user_budget(self):
        from .models import Budget
        b = Budget.objects.create(
            user=self.other, amount=100, month='2026-12-01'
        )
        r = self.client.get(reverse('budget-detail', args=[b.id]))
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)


    def test_report_summary(self):
        wallet = self.make_wallet()
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='income',
            amount=700, label='Salaire', date='2026-12-10',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=200, label='Yassir', date='2026-12-11',
        )
        r = self.client.get(reverse('report-summary'), {'month': '2026-12'})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data['income']), 700.0)
        self.assertEqual(float(r.data['expense']), 200.0)
        self.assertEqual(float(r.data['net']), 500.0)

    def test_report_by_category(self):
        wallet = self.make_wallet()
        cat = Category.objects.create(name_ar='نقل', name_fr='Transport')
        Transaction.objects.create(
            user=self.user, wallet=wallet, category=cat, type='expense',
            amount=300, label='Bus', date='2026-12-10',
        )
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=100, label='Divers', date='2026-12-10',
        )
        r = self.client.get(reverse('report-by-category'), {'month': '2026-12'})
        self.assertEqual(float(r.data['total_expense']), 400.0)
        self.assertEqual(len(r.data['categories']), 2)
        self.assertEqual(r.data['categories'][0]['percentage'], 75.0)

    def test_report_evolution_returns_requested_months(self):
        r = self.client.get(reverse('report-evolution'), {'months': 3})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.data['months']), 3)

    def test_reports_isolated_per_user(self):
        wallet = self.make_wallet(user=self.other)
        Transaction.objects.create(
            user=self.other, wallet=wallet, type='income',
            amount=999, label='X', date='2026-12-10',
        )
        r = self.client.get(reverse('report-summary'), {'month': '2026-12'})
        self.assertEqual(float(r.data['income']), 0.0)



    def test_next_date_rules(self):
        self.assertEqual(next_date(date(2026, 12, 1), 'weekly'), date(2026, 12, 8))
        self.assertEqual(next_date(date(2026, 12, 25), 'monthly'), date(2027, 1, 25))
        self.assertEqual(next_date(date(2026, 1, 31), 'monthly'), date(2026, 2, 28))
        self.assertEqual(next_date(date(2026, 3, 10), 'yearly'), date(2027, 3, 10))

    def test_process_due_creates_transaction_and_advances(self):
        wallet = self.make_wallet()
        p = RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=30000,
            label='Loyer', frequency='monthly', next_due_date=date(2026, 12, 25),
        )
        created = process_due_payments(today=date(2026, 12, 25))
        self.assertEqual(created, 1)
        self.assertEqual(Transaction.objects.count(), 1)
        p.refresh_from_db()
        self.assertEqual(p.next_due_date, date(2027, 1, 25))

    def test_process_due_is_idempotent(self):
        wallet = self.make_wallet()
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=100,
            label='Abo', frequency='monthly', next_due_date=date(2026, 12, 25),
        )
        process_due_payments(today=date(2026, 12, 25))
        process_due_payments(today=date(2026, 12, 25))
        self.assertEqual(Transaction.objects.count(), 1)

    def test_process_due_catches_up_missed_cycles(self):
        wallet = self.make_wallet()
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=100,
            label='Abo', frequency='weekly', next_due_date=date(2026, 12, 1),
        )
        created = process_due_payments(today=date(2026, 12, 15))
        self.assertEqual(created, 3)  # 1 و8 و15

    def test_inactive_or_future_payment_skipped(self):
        wallet = self.make_wallet()
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=100,
            label='Off', frequency='monthly', next_due_date=date(2026, 12, 1),
            is_active=False,
        )
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=100,
            label='Future', frequency='monthly', next_due_date=date(2027, 1, 1),
        )
        self.assertEqual(process_due_payments(today=date(2026, 12, 25)), 0)



    def _budget_with_spent(self, amount, spent):
        from .models import Budget
        wallet = self.make_wallet()
        Budget.objects.create(user=self.user, amount=amount, month='2026-12-01')
        Transaction.objects.create(
            user=self.user, wallet=wallet, type='expense',
            amount=spent, label='X', date='2026-12-10',
        )

    def test_alert_80_percent(self):
        self._budget_with_spent(1000, 850)
        self.assertEqual(check_budget_alerts(self.user, 2026, 12), 1)
        self.assertEqual(Notification.objects.get().kind, 'budget_80')

    def test_alert_100_percent_creates_both(self):
        self._budget_with_spent(1000, 1200)
        self.assertEqual(check_budget_alerts(self.user, 2026, 12), 2)

    def test_alert_not_duplicated(self):
        self._budget_with_spent(1000, 850)
        check_budget_alerts(self.user, 2026, 12)
        check_budget_alerts(self.user, 2026, 12)
        self.assertEqual(Notification.objects.count(), 1)

    def test_no_alert_below_80(self):
        self._budget_with_spent(1000, 500)
        self.assertEqual(check_budget_alerts(self.user, 2026, 12), 0)

    def test_alert_created_on_transaction_post(self):
        from .models import Budget
        wallet = self.make_wallet()
        Budget.objects.create(user=self.user, amount=1000, month='2026-12-01')
        self.client.post(reverse('transaction-list'), {
            'wallet': wallet.id, 'type': 'expense', 'amount': '900',
            'label': 'Gros achat', 'date': '2026-12-10',
        })
        self.assertEqual(Notification.objects.filter(user=self.user).count(), 1)

    def test_notifications_api(self):
        Notification.objects.create(
            user=self.user, kind='budget_80', title='T', message='M',
            dedupe_key='k1',
        )
        Notification.objects.create(
            user=self.other, kind='budget_80', title='T', message='M',
            dedupe_key='k2',
        )
        r = self.client.get(reverse('notification-list'))
        self.assertEqual(len(r.data), 1)
        nid = r.data[0]['id']
        r = self.client.patch(
            reverse('notification-detail', args=[nid]), {'is_read': True}
        )
        self.assertTrue(r.data['is_read'])
        r = self.client.get(reverse('notification-list'), {'unread': 'true'})
        self.assertEqual(len(r.data), 0)


    def test_payment_reminder_created_for_tomorrow(self):
        wallet = self.make_wallet()
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=30000,
            label='Loyer', frequency='monthly', next_due_date=date(2026, 12, 26),
        )
        n = check_due_payment_reminders(today=date(2026, 12, 25))
        self.assertEqual(n, 1)
        self.assertEqual(Notification.objects.get().kind, 'payment_due')

    def test_payment_reminder_not_duplicated_or_inactive(self):
        wallet = self.make_wallet()
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=100,
            label='A', frequency='monthly', next_due_date=date(2026, 12, 26),
        )
        RecurringPayment.objects.create(
            user=self.user, wallet=wallet, type='expense', amount=100,
            label='B', frequency='monthly', next_due_date=date(2026, 12, 26),
            is_active=False,
        )
        check_due_payment_reminders(today=date(2026, 12, 25))
        check_due_payment_reminders(today=date(2026, 12, 25))
        self.assertEqual(Notification.objects.count(), 1)



    def test_create_goal_and_contribution(self):
        r = self.client.post(reverse('goal-list'), {
            'name': 'Voyage', 'target_amount': '100000',
            'target_date': '2027-12-01',
        })
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        gid = r.data['id']
        r = self.client.post(
            reverse('contribution-list', args=[gid]),
            {'amount': '10000', 'date': '2026-12-21'},
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        r = self.client.get(reverse('goal-detail', args=[gid]))
        self.assertEqual(float(r.data['saved']), 10000.0)
        self.assertEqual(float(r.data['remaining']), 90000.0)
        self.assertEqual(r.data['percentage'], 10.0)

    def test_goal_without_contributions_has_no_projection(self):
        goal = SavingsGoal.objects.create(
            user=self.user, name='G', target_amount=1000,
            target_date='2027-12-01',
        )
        r = self.client.get(reverse('goal-detail', args=[goal.id]))
        self.assertIsNone(r.data['projected_date'])

    def test_goal_completed_percentage_capped(self):
        goal = SavingsGoal.objects.create(
            user=self.user, name='G', target_amount=1000,
            target_date='2027-12-01',
        )
        Contribution.objects.create(goal=goal, amount=1500, date='2026-12-01')
        r = self.client.get(reverse('goal-detail', args=[goal.id]))
        self.assertEqual(r.data['percentage'], 100.0)
        self.assertEqual(float(r.data['remaining']), 0.0)

    def test_negative_goal_or_contribution_rejected(self):
        r = self.client.post(reverse('goal-list'), {
            'name': 'X', 'target_amount': '-1', 'target_date': '2027-12-01',
        })
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        goal = SavingsGoal.objects.create(
            user=self.user, name='G', target_amount=1000,
            target_date='2027-12-01',
        )
        r = self.client.post(
            reverse('contribution-list', args=[goal.id]),
            {'amount': '-5', 'date': '2026-12-21'},
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cannot_access_other_user_goal(self):
        goal = SavingsGoal.objects.create(
            user=self.other, name='Secret', target_amount=1000,
            target_date='2027-12-01',
        )
        r = self.client.get(reverse('goal-detail', args=[goal.id]))
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)
        r = self.client.post(
            reverse('contribution-list', args=[goal.id]),
            {'amount': '10', 'date': '2026-12-21'},
        )
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_contribution(self):
        goal = SavingsGoal.objects.create(
            user=self.user, name='G', target_amount=1000,
            target_date='2027-12-01',
        )
        c = Contribution.objects.create(goal=goal, amount=100, date='2026-12-01')
        r = self.client.delete(
            reverse('contribution-detail', args=[goal.id, c.id])
        )
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Contribution.objects.count(), 0)
