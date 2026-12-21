
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView


from .models import Category, Wallet
from .serializers import CategorySerializer, WalletSerializer



class WalletListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=WalletSerializer(many=True))
    def get(self, request):
        wallets = Wallet.objects.filter(user=request.user)
        serializer = WalletSerializer(wallets, many=True)
        return Response(serializer.data)

    @extend_schema(request=WalletSerializer, responses={201: WalletSerializer})
    def post(self, request):
        serializer = WalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WalletDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_wallet(self, request, pk):
        return get_object_or_404(Wallet, pk=pk, user=request.user)

    @extend_schema(responses=WalletSerializer)
    def get(self, request, pk):
        wallet = self.get_wallet(request, pk)
        return Response(WalletSerializer(wallet).data)

    @extend_schema(request=WalletSerializer, responses=WalletSerializer)
    def patch(self, request, pk):
        wallet = self.get_wallet(request, pk)
        serializer = WalletSerializer(wallet, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        wallet = self.get_wallet(request, pk)
        wallet.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
class CategoryListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses=CategorySerializer(many=True))
    def get(self, request):
        categories = Category.objects.filter(
            Q(user__isnull=True) | Q(user=request.user)
        )
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    @extend_schema(request=CategorySerializer, responses={201: CategorySerializer})
    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CategoryDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_category(self, request, pk):
        return get_object_or_404(Category, pk=pk, user=request.user)

    @extend_schema(request=CategorySerializer, responses=CategorySerializer)
    def patch(self, request, pk):
        category = self.get_category(request, pk)
        serializer = CategorySerializer(category, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        category = self.get_category(request, pk)
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


