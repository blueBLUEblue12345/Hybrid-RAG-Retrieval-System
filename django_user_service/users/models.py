from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class TokenExpiry(models.Model):
    """Token过期时间记录"""
    token_key = models.CharField(max_length=40, primary_key=True, verbose_name="Token Key")
    user = models.ForeignKey(
        "User",
        related_name="token_expiries",
        on_delete=models.CASCADE,
        verbose_name="用户"
    )
    expires_at = models.DateTimeField(verbose_name="过期时间")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "Token过期记录"
        verbose_name_plural = verbose_name

    def is_expired(self):
        return timezone.now() >= self.expires_at

    def __str__(self):
        return f"{self.user.username} - expires {self.expires_at}"


class Role(models.Model):
    """角色模型"""
    name = models.CharField(max_length=50, unique=True, verbose_name="角色名称")
    code = models.CharField(max_length=50, unique=True, verbose_name="角色编码")
    description = models.TextField(blank=True, default="", verbose_name="描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "角色"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class User(AbstractUser):
    """自定义用户模型"""
    ROLE_CHOICES = [
        ("admin", "管理员"),
        ("user", "普通用户"),
        ("viewer", "访客"),
    ]

    phone = models.CharField(max_length=20, blank=True, default="", verbose_name="手机号")
    avatar = models.URLField(max_length=500, blank=True, default="", verbose_name="头像")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="user", verbose_name="角色")
    is_active = models.BooleanField(default=True, verbose_name="是否激活")
    last_login_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name="最后登录IP")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = verbose_name
        ordering = ["-date_joined"]
        indexes = [
            models.Index(fields=["username"], name="idx_username"),
            models.Index(fields=["email"], name="idx_email"),
            models.Index(fields=["role"], name="idx_role"),
        ]

    def __str__(self):
        return self.username


class UserPermission(models.Model):
    """用户权限模型 - 细粒度权限控制"""
    PERMISSION_CHOICES = [
        ("user:read", "查看用户"),
        ("user:write", "编辑用户"),
        ("user:delete", "删除用户"),
        ("user:create", "创建用户"),
        ("role:read", "查看角色"),
        ("role:write", "编辑角色"),
        ("role:delete", "删除角色"),
        ("role:create", "创建角色"),
        ("system:config", "系统配置"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="permissions", verbose_name="用户")
    permission = models.CharField(max_length=50, choices=PERMISSION_CHOICES, verbose_name="权限")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "用户权限"
        verbose_name_plural = verbose_name
        unique_together = ("user", "permission")

    def __str__(self):
        return f"{self.user.username} - {self.permission}"


class LoginLog(models.Model):
    """登录日志"""
    STATUS_CHOICES = [
        ("success", "成功"),
        ("failed", "失败"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="login_logs")
    username = models.CharField(max_length=150, verbose_name="登录用户名")
    ip_address = models.GenericIPAddressField(verbose_name="IP地址")
    user_agent = models.TextField(blank=True, default="", verbose_name="User-Agent")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, verbose_name="状态")
    failure_reason = models.CharField(max_length=255, blank=True, default="", verbose_name="失败原因")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="登录时间")

    class Meta:
        verbose_name = "登录日志"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["username", "-created_at"], name="idx_login_username"),
            models.Index(fields=["-created_at"], name="idx_login_time"),
        ]

    def __str__(self):
        return f"{self.username} - {self.status} - {self.created_at}"
