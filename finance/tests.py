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


