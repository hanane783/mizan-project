from django.urls import path

from .views import (
    CategoryDetailView,
    CategoryListView,
    WalletDetailView,
    WalletListView,
)

urlpatterns = [
    path('wallets/', WalletListView.as_view(), name='wallet-list'),
    path('wallets/<int:pk>/', WalletDetailView.as_view(), name='wallet-detail'),
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),
]
