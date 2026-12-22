from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from unittest.mock import patch
from django.core.cache import cache
from .throttles import AuthRateThrottle

class AuthTests(APITestCase):
  
    def setUp(self):
       
        cache.clear()
        self.user_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'Mizan@2026test',
        }


    def test_register_success(self):
        response = self.client.post(reverse('register'), self.user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn('password', response.data)
        self.assertEqual(User.objects.count(), 1)

    def test_register_weak_password(self):
        self.user_data['password'] = '123'
        response = self.client.post(reverse('register'), self.user_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        User.objects.create_user(**self.user_data)
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'Mizan@2026test',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_profile_requires_token(self):
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)



    def test_profile_with_token(self):
        User.objects.create_user(**self.user_data)
        login = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'Mizan@2026test',
        })
        token = login.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')

    def test_profile_update(self):
        User.objects.create_user(**self.user_data)
        login = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'Mizan@2026test',
        })
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login.data['access']}"
        )
        response = self.client.patch(reverse('profile'), {'language': 'ar'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['language'], 'ar')

    def _reset_params(self, user):
        return {
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': default_token_generator.make_token(user),
        }

    def test_password_reset_request_sends_email(self):
        User.objects.create_user(**self.user_data)
        r = self.client.post(
            reverse('password-reset'), {'email': 'testuser@example.com'}
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_unknown_email_same_response(self):
        r = self.client.post(
            reverse('password-reset'), {'email': 'nobody@example.com'}
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 0)

    def test_password_reset_confirm_success(self):
        user = User.objects.create_user(**self.user_data)
        data = {**self._reset_params(user), 'new_password': 'NewPass@2026x'}
        r = self.client.post(reverse('password-reset-confirm'), data)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.check_password('NewPass@2026x'))

    def test_password_reset_token_single_use(self):
        user = User.objects.create_user(**self.user_data)
        data = {**self._reset_params(user), 'new_password': 'NewPass@2026x'}
        self.client.post(reverse('password-reset-confirm'), data)
        r = self.client.post(reverse('password-reset-confirm'), data)
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_reset_invalid_token_or_weak_password(self):
        user = User.objects.create_user(**self.user_data)
        r = self.client.post(reverse('password-reset-confirm'), {
            'uid': self._reset_params(user)['uid'],
            'token': 'bad-token', 'new_password': 'NewPass@2026x',
        })
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        data = {**self._reset_params(user), 'new_password': '123'}
        r = self.client.post(reverse('password-reset-confirm'), data)
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)


  
    def test_login_rate_limited(self):
     

        self.addCleanup(cache.clear)
        with patch.object(AuthRateThrottle, 'get_rate', return_value='3/min'):
            codes = [
                self.client.post(reverse('login'), {
                    'username': 'x', 'password': 'y',
                }).status_code
                for _ in range(5)
            ]
        self.assertIn(status.HTTP_429_TOO_MANY_REQUESTS, codes)
