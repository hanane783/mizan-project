from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import ProfileSerializer, RegisterSerializer
from drf_spectacular.utils import extend_schema



class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    @extend_schema(request=RegisterSerializer, responses={201: RegisterSerializer})

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    @extend_schema(responses=ProfileSerializer)
    def get(self, request):    
        serializer = ProfileSerializer(request.user) 
        return Response(serializer.data)

    @extend_schema(request=ProfileSerializer, responses=ProfileSerializer)
    def patch(self, request):
        serializer = ProfileSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)