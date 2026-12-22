from django.urls import path
from .reports import (
    ReportByCategoryView,
    ReportEvolutionView,
    ReportSummaryView,
)



from .views import (
    CategoryDetailView,
    CategoryListView,
    TransactionListView,
    TransactionDetailView,
    WalletDetailView,
    WalletListView,
    BudgetListView,
    BudgetDetailView,
    RecurringPaymentDetailView,
    RecurringPaymentListView,
    NotificationDetailView,
    NotificationListView,
    NotificationReadAllView,



    


)


urlpatterns = [
    path('wallets/', WalletListView.as_view(), name='wallet-list'),
    path('wallets/<int:pk>/', WalletDetailView.as_view(), name='wallet-detail'),
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category-detail'),
    path('transactions/', TransactionListView.as_view(), name='transaction-list'),
    path('transactions/<int:pk>/', TransactionDetailView.as_view(), name='transaction-detail'),
    path('budgets/', BudgetListView.as_view(), name='budget-list'),
    path('budgets/<int:pk>/', BudgetDetailView.as_view(), name='budget-detail'),
    path('reports/summary/', ReportSummaryView.as_view(), name='report-summary'),
    path('reports/by-category/', ReportByCategoryView.as_view(), name='report-by-category'),
    path('reports/evolution/', ReportEvolutionView.as_view(), name='report-evolution'),
    path('recurring/', RecurringPaymentListView.as_view(), name='recurring-list'),
    path('recurring/<int:pk>/', RecurringPaymentDetailView.as_view(), name='recurring-detail'),
    path('notifications/', NotificationListView.as_view(), name='notification-list'),
    path('notifications/read-all/', NotificationReadAllView.as_view(), name='notification-read-all'),
    path('notifications/<int:pk>/', NotificationDetailView.as_view(), name='notification-detail'),






]
