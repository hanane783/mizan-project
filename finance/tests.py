from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User

from .models import Category, Transaction, Wallet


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


