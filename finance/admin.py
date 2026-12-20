from django.contrib import admin

from .models import Budget, Category, Transaction, Wallet

admin.site.register([Wallet, Category, Transaction, Budget])