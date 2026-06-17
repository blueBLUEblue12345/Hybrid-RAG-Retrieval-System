from django.conf import settings
from django.utils import timezone
from rest_framework import authentication, exceptions
from rest_framework.authtoken.models import Token
from .models import TokenExpiry


class ExpiringTokenAuthentication(authentication.BaseAuthentication):
    """支持过期机制的Token认证"""

    keyword = "Token"

    def authenticate(self, request):
        auth = authentication.get_authorization_header(request).split()
        if not auth or auth[0].lower() != self.keyword.lower().encode():
            return None

        if len(auth) == 1:
            raise exceptions.AuthenticationFailed("无效的Token格式")
        elif len(auth) > 2:
            raise exceptions.AuthenticationFailed("无效的Token格式")

        try:
            token_key = auth[1].decode()
        except UnicodeDecodeError:
            raise exceptions.AuthenticationFailed("无效的Token编码")

        try:
            token = Token.objects.select_related("user").get(key=token_key)
        except Token.DoesNotExist:
            raise exceptions.AuthenticationFailed("无效的Token")

        if not token.user.is_active:
            raise exceptions.AuthenticationFailed("账号已被禁用")

        # 检查Token是否过期
        try:
            expiry = TokenExpiry.objects.get(token_key=token_key)
            if expiry.is_expired():
                token.delete()
                raise exceptions.AuthenticationFailed("Token已过期，请重新登录")
        except TokenExpiry.DoesNotExist:
            # 没有过期记录，使用默认过期时间
            token_age = timezone.now() - token.created
            max_age = timezone.timedelta(seconds=settings.AUTH_TOKEN_EXPIRY)
            if token_age > max_age:
                token.delete()
                raise exceptions.AuthenticationFailed("Token已过期，请重新登录")

        return (token.user, token)


class APIKeyAuthentication(authentication.BaseAuthentication):
    """API Key认证 - 用于服务间调用"""

    def authenticate(self, request):
        api_key = request.META.get(f"HTTP_{settings.API_KEY_HEADER.upper().replace('-', '_')}")
        if not api_key:
            return None

        if api_key in settings.SERVICE_API_KEYS:
            return (None, api_key)

        raise exceptions.AuthenticationFailed("无效的API Key")
