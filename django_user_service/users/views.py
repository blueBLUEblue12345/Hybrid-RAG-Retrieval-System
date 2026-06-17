import logging
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from .serializers import (
    LoginSerializer, RegisterSerializer, UserListSerializer,
    UserDetailSerializer, UserCreateSerializer, UserUpdateSerializer,
    PasswordChangeSerializer, ProfileUpdateSerializer, LoginLogSerializer,
)
from .models import LoginLog, TokenExpiry
from .permissions import IsAdminUser

logger = logging.getLogger("users")
User = get_user_model()


def _get_client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def _log_login(username, ip, user_agent, user=None, login_status="success", reason=""):
    LoginLog.objects.create(
        user=user,
        username=username,
        ip_address=ip,
        user_agent=user_agent[:500],
        status=login_status,
        failure_reason=reason,
    )


class LoginView(APIView):
    """用户登录"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        ip = _get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")

        user = authenticate(request, username=username, password=password)
        if user is None:
            _log_login(username, ip, ua, login_status="failed", reason="用户名或密码错误")
            return Response({"detail": "用户名或密码错误"}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_active:
            _log_login(username, ip, ua, user=user, login_status="failed", reason="账号已禁用")
            return Response({"detail": "账号已被禁用"}, status=status.HTTP_403_FORBIDDEN)

        token, _ = Token.objects.get_or_create(user=user)
        # 创建或更新Token过期记录
        expires_at = timezone.now() + timezone.timedelta(seconds=settings.AUTH_TOKEN_EXPIRY)
        TokenExpiry.objects.update_or_create(
            token_key=token.key,
            defaults={"user": user, "expires_at": expires_at},
        )
        user.last_login_ip = ip
        user.save(update_fields=["last_login_ip"])

        _log_login(username, ip, ua, user=user)

        return Response({
            "user": UserDetailSerializer(user).data,
            "token": token.key,
            "expires_in": settings.AUTH_TOKEN_EXPIRY,
        })


class RegisterView(APIView):
    """用户注册"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.create_user(
            username=serializer.validated_data["username"],
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        token, _ = Token.objects.get_or_create(user=user)
        # 创建Token过期记录
        expires_at = timezone.now() + timezone.timedelta(seconds=settings.AUTH_TOKEN_EXPIRY)
        TokenExpiry.objects.create(
            token_key=token.key,
            user=user,
            expires_at=expires_at,
        )

        return Response({
            "user": UserDetailSerializer(user).data,
            "token": token.key,
            "expires_in": settings.AUTH_TOKEN_EXPIRY,
        }, status=status.HTTP_201_CREATED)


class LogoutView(APIView):
    """用户登出"""
    def post(self, request):
        token = request.user.auth_token
        TokenExpiry.objects.filter(token_key=token.key).delete()
        token.delete()
        return Response({"detail": "登出成功"})


class RefreshTokenView(APIView):
    """刷新Token - 延长过期时间"""
    def post(self, request):
        token = request.user.auth_token
        expires_at = timezone.now() + timezone.timedelta(seconds=settings.AUTH_TOKEN_EXPIRY)
        TokenExpiry.objects.update_or_create(
            token_key=token.key,
            defaults={"user": request.user, "expires_at": expires_at},
        )
        return Response({
            "token": token.key,
            "expires_in": settings.AUTH_TOKEN_EXPIRY,
        })


class MeView(APIView):
    """获取当前用户信息"""
    def get(self, request):
        return Response(UserDetailSerializer(request.user).data)


class ProfileView(APIView):
    """修改个人信息"""
    def put(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserDetailSerializer(request.user).data)


class PasswordChangeView(APIView):
    """修改密码"""
    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not request.user.check_password(serializer.validated_data["old_password"]):
            return Response({"old_password": "原密码错误"}, status=status.HTTP_400_BAD_REQUEST)

        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()

        request.user.auth_token.delete()
        return Response({"detail": "密码修改成功，请重新登录"})


class UserListView(APIView):
    """用户列表 - 管理员"""
    permission_classes = [IsAdminUser]
    ALLOWED_ORDERING = {"date_joined", "-date_joined", "last_login", "-last_login", "username", "-username"}

    def get(self, request):
        qs = User.objects.all()

        role = request.query_params.get("role")
        if role:
            qs = qs.filter(role=role)

        is_active = request.query_params.get("is_active")
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")

        search = request.query_params.get("search")
        if search:
            qs = qs.filter(username__icontains=search) | qs.filter(email__icontains=search)

        ordering = request.query_params.get("ordering", "-date_joined")
        if ordering in self.ALLOWED_ORDERING:
            qs = qs.order_by(ordering)
        else:
            qs = qs.order_by("-date_joined")

        page = int(request.query_params.get("page", 1))
        page_size = int(request.query_params.get("page_size", 20))
        total = qs.count()
        users = qs[(page - 1) * page_size : page * page_size]

        return Response({
            "users": UserListSerializer(users, many=True).data,
            "total": total,
            "page": page,
            "page_size": page_size,
        })


class UserDetailView(APIView):
    """用户详情/编辑/删除"""
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"detail": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)
        return Response(UserDetailSerializer(user).data)

    def put(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"detail": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserDetailSerializer(user).data)

    def delete(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"detail": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)
        if user == request.user:
            return Response({"detail": "不能删除自己"}, status=status.HTTP_400_BAD_REQUEST)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserCreateView(APIView):
    """管理员创建用户"""
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserDetailSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginLogView(APIView):
    """登录日志 - 管理员"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        qs = LoginLog.objects.all()

        username = request.query_params.get("username")
        if username:
            qs = qs.filter(username__icontains=username)

        page = int(request.query_params.get("page", 1))
        page_size = int(request.query_params.get("page_size", 50))
        total = qs.count()
        logs = qs[(page - 1) * page_size : page * page_size]

        return Response({
            "logs": LoginLogSerializer(logs, many=True).data,
            "total": total,
            "page": page,
            "page_size": page_size,
        })
