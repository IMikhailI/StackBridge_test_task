import jwt
from rest_framework import authentication, exceptions
from .models import AuthSession
from .tokens import decode_access_token


class JWTAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        header = authentication.get_authorization_header(request).split()
        if not header:
            return None
        if len(header) != 2 or header[0].decode().lower() != self.keyword.lower():
            raise exceptions.AuthenticationFailed("Invalid Authorization header")
        try:
            payload = decode_access_token(header[1].decode())
            if payload.get("type") != "access":
                raise exceptions.AuthenticationFailed("Invalid token type")
            session = AuthSession.objects.select_related("user").get(
                id=payload["jti"], user_id=payload["sub"]
            )
        except (jwt.InvalidTokenError, KeyError, ValueError, AuthSession.DoesNotExist):
            raise exceptions.AuthenticationFailed("Invalid or expired token")
        if not session.is_valid or not session.user.is_active:
            raise exceptions.AuthenticationFailed("Session is inactive")
        return session.user, session

    def authenticate_header(self, request):
        return self.keyword
