from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Role, UserPermission, LoginLog

User = get_user_model()


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=128, write_only=True)


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3, max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=6, max_length=128, write_only=True)
    password_confirm = serializers.CharField(min_length=6, max_length=128, write_only=True)

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError({"password_confirm": "两次输入的密码不一致"})
        if User.objects.filter(username=attrs["username"]).exists():
            raise serializers.ValidationError({"username": "用户名已存在"})
        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError({"email": "邮箱已被注册"})
        return attrs


class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "avatar", "role", "is_active", "date_joined", "last_login"]


class UserDetailSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "phone", "avatar", "role",
            "is_active", "is_staff", "date_joined", "last_login",
            "last_login_ip", "permissions",
        ]

    def get_permissions(self, obj):
        return list(obj.permissions.values_list("permission", flat=True))


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(min_length=6, max_length=128, write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "phone", "role", "is_active", "is_staff"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["email", "phone", "avatar", "role", "is_active", "is_staff"]


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(min_length=6, max_length=128, write_only=True)
    new_password_confirm = serializers.CharField(min_length=6, max_length=128, write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "两次输入的密码不一致"})
        return attrs


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["email", "phone", "avatar"]


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "name", "code", "description", "is_active", "created_at", "updated_at"]


class PermissionSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = UserPermission
        fields = ["id", "user", "username", "permission", "created_at"]


class LoginLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginLog
        fields = ["id", "username", "ip_address", "user_agent", "status", "failure_reason", "created_at"]
