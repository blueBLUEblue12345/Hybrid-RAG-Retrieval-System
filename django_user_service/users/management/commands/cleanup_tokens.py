"""管理命令: 清理过期的Token"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from rest_framework.authtoken.models import Token
from users.models import TokenExpiry


class Command(BaseCommand):
    help = "清理所有已过期的Token"

    def handle(self, *args, **options):
        now = timezone.now()

        # 清理有明确过期时间的Token
        expired_with_record = TokenExpiry.objects.filter(expires_at__lte=now)
        count_with_record = expired_with_record.count()
        for expiry in expired_with_record:
            try:
                Token.objects.filter(key=expiry.token_key).delete()
            except Token.DoesNotExist:
                pass
        expired_with_record.delete()

        # 清理超过默认过期时间的Token（无明确过期记录）
        from django.conf import settings
        max_age = timezone.timedelta(seconds=settings.AUTH_TOKEN_EXPIRY)
        cutoff = now - max_age
        old_tokens = Token.objects.filter(created__lt=cutoff)
        count_old = old_tokens.count()
        old_tokens.delete()

        total = count_with_record + count_old
        self.stdout.write(self.style.SUCCESS(f"已清理 {total} 个过期Token (有记录: {count_with_record}, 超时: {count_old})"))
