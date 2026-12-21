from django.db.models import Sum
from rest_framework import serializers

from .models import Category, Wallet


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
