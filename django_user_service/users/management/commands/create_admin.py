"""管理命令: 创建初始管理员用户"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = "创建初始管理员用户"

    def add_arguments(self, parser):
        parser.add_argument("--username", type=str, required=True, help="管理员用户名")
        parser.add_argument("--email", type=str, required=True, help="管理员邮箱")
        parser.add_argument("--password", type=str, required=True, help="管理员密码")

    def handle(self, *args, **options):
        username = options["username"]
        email = options["email"]
        password = options["password"]

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"用户 '{username}' 已存在"))
            return

        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role="admin",
        )
        self.stdout.write(self.style.SUCCESS(f"管理员 '{username}' 创建成功"))
