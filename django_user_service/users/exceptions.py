import logging
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler
from django.db import DatabaseError

logger = logging.getLogger("users")


def custom_exception_handler(exc, context):
    """自定义异常处理"""
    response = exception_handler(exc, context)

    if response is not None:
        response.data["status_code"] = response.status_code
        return response

    if isinstance(exc, DatabaseError):
        logger.exception("Database error")
        return Response(
            {"detail": "数据库错误，请稍后重试"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    logger.exception("Unhandled exception")
    return Response(
        {"detail": "服务器内部错误"},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
