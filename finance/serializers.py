
from datetime import date

from django.db.models import Q, Sum
from rest_framework import serializers

from .models import (
    Budget,
    Category,
    Contribution,
    Notification,
    RecurringPayment,
    SavingsGoal,
    Transaction,
    Wallet,
)



class WalletSerializer(serializers.ModelSerializer):
    balance = serializers.SerializerMethodField()

    class Meta:
        model = Wallet
        fields = ('id', 'name', 'type', 'initial_balance', 'balance', 'created_at')
        read_only_fields = ('id', 'balance', 'created_at')

    def get_balance(self, obj):
        transactions = obj.transactions.all()
        income = transactions.filter(type='income').aggregate(
            total=Sum('amount')
        )['total'] or 0
        expense = transactions.filter(type='expense').aggregate(
            total=Sum('amount')
        )['total'] or 0
        return obj.initial_balance + income - expense
    
    def validate_initial_balance(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "L'initial balance ne peut pas être négatif."
            )
        return value




class CategorySerializer(serializers.ModelSerializer):
    is_default = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ('id', 'name_ar', 'name_fr', 'icon', 'color', 'is_default')
        read_only_fields = ('id', 'is_default')

    def get_is_default(self, obj):
        return obj.user_id is None



class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = (
            'id', 'wallet', 'category', 'type',
            'amount', 'label', 'date', 'created_at',
        )
        read_only_fields = ('id', 'created_at')

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Le montant doit être positif."
            )
        return value

    def validate_wallet(self, wallet):
        user = self.context['request'].user
        if wallet.user != user:
            raise serializers.ValidationError("Portefeuille invalide.")
        return wallet

    def validate_category(self, category):
        user = self.context['request'].user
        if category is not None and category.user_id not in (None, user.id):
            raise serializers.ValidationError("Catégorie invalide.")
        return category




class BudgetSerializer(serializers.ModelSerializer):
    spent = serializers.SerializerMethodField()
    remaining = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = (
            'id', 'category', 'amount', 'month',
            'spent', 'remaining', 'percentage',
        )
        read_only_fields = ('id', 'spent', 'remaining', 'percentage')

    def get_spent(self, obj):
        transactions = Transaction.objects.filter(
            user=obj.user,
            type='expense',
            date__year=obj.month.year,
            date__month=obj.month.month,
        )
        if obj.category_id:
            transactions = transactions.filter(category_id=obj.category_id)
        return transactions.aggregate(total=Sum('amount'))['total'] or 0

    def get_remaining(self, obj):
        return obj.amount - self.get_spent(obj)

    def get_percentage(self, obj):
        if obj.amount == 0:
            return 0
        return round(float(self.get_spent(obj)) / float(obj.amount) * 100, 1)

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être positif.")
        return value

    def validate_month(self, value):
        return value.replace(day=1)

    def validate_category(self, category):
        user = self.context['request'].user
        if category is not None and category.user_id not in (None, user.id):
            raise serializers.ValidationError("Catégorie invalide.")
        return category


class RecurringPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecurringPayment
        fields = (
            'id', 'wallet', 'category', 'type', 'amount', 'label',
            'frequency', 'next_due_date', 'is_active', 'created_at',
        )
        read_only_fields = ('id', 'created_at')

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être positif.")
        return value

    def validate_wallet(self, wallet):
        user = self.context['request'].user
        if wallet.user != user:
            raise serializers.ValidationError("Portefeuille invalide.")
        return wallet

    def validate_category(self, category):
        user = self.context['request'].user
        if category is not None and category.user_id not in (None, user.id):
            raise serializers.ValidationError("Catégorie invalide.")
        return category


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'kind', 'title', 'message', 'is_read', 'created_at')
        read_only_fields = ('id', 'kind', 'title', 'message', 'created_at')




class ContributionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contribution
        fields = ('id', 'amount', 'date', 'created_at')
        read_only_fields = ('id', 'created_at')

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être positif.")
        return value


class SavingsGoalSerializer(serializers.ModelSerializer):
    saved = serializers.SerializerMethodField()
    remaining = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()
    monthly_needed = serializers.SerializerMethodField()
    projected_date = serializers.SerializerMethodField()

    class Meta:
        model = SavingsGoal
        fields = (
            'id', 'name', 'target_amount', 'target_date', 'created_at',
            'saved', 'remaining', 'percentage', 'monthly_needed',
            'projected_date',
        )
        read_only_fields = ('id', 'created_at')

    def _saved(self, obj):
        return obj.contributions.aggregate(total=Sum('amount'))['total'] or 0

    def get_saved(self, obj):
        return self._saved(obj)

    def get_remaining(self, obj):
        return max(obj.target_amount - self._saved(obj), 0)

    def get_percentage(self, obj):
        if obj.target_amount == 0:
            return 0
        return min(round(float(self._saved(obj)) / float(obj.target_amount) * 100, 1), 100.0)

    def get_monthly_needed(self, obj):
        """المبلغ الشهري المطلوب للوصول للهدف في تاريخه."""
        remaining = self.get_remaining(obj)
        if remaining == 0:
            return 0
        today = date.today()
        months = (obj.target_date.year - today.year) * 12 + (
            obj.target_date.month - today.month
        )
        if months <= 0:
            return remaining
        return round(float(remaining) / months, 2)

    def get_projected_date(self, obj):
        """تاريخ الوصول المتوقع حسب متوسط المساهمة الشهرية (بدون ذكاء اصطناعي)."""
        remaining = self.get_remaining(obj)
        if remaining == 0:
            return date.today().isoformat()
        first = obj.contributions.order_by('date').first()
        saved = self._saved(obj)
        if not first or saved <= 0:
            return None
        today = date.today()
        months_elapsed = max(
            (today.year - first.date.year) * 12 + (today.month - first.date.month) + 1,
            1,
        )
        monthly_avg = float(saved) / months_elapsed
        months_left = int(-(-float(remaining) // monthly_avg))  # تقريب للأعلى
        total = today.month - 1 + months_left
        year = today.year + total // 12
        month = total % 12 + 1
        return date(year, month, 1).isoformat()

    def validate_target_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être positif.")
        return value
