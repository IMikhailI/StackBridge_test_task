from django.conf import settings
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import AuthSession
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer
from .tokens import create_access_token


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        session = AuthSession.objects.create(user=user, expires_at=timezone.now() + settings.JWT_ACCESS_TTL)
        return Response({
            "access_token": create_access_token(session),
            "token_type": "Bearer",
            "expires_at": session.expires_at,
            "user": UserSerializer(user).data,
        })


class LogoutView(APIView):
    def post(self, request):
        request.auth.revoked_at = timezone.now()
        request.auth.save(update_fields=["revoked_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active", "updated_at"])
        instance.auth_sessions.filter(revoked_at__isnull=True).update(revoked_at=timezone.now())
