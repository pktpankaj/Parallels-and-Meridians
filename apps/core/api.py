from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from .context import request_id_var
from .errors import DomainError


class StandardPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100


def _envelope(code, message, details=None):
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
            "request_id": request_id_var.get(),
        }
    }


def exception_handler(exc, context):
    """One error shape for people, clients and agents."""
    if isinstance(exc, DomainError):
        return Response(_envelope(exc.code, str(exc.message)), status=exc.status)
    response = drf_exception_handler(exc, context)
    if response is None:
        return None
    if response.status_code == status.HTTP_400_BAD_REQUEST:
        response.data = _envelope("invalid", "The request is not valid.", response.data)
    else:
        detail = getattr(exc, "detail", "") or response.data.get("detail", "")
        code = getattr(detail, "code", "") or "error"
        response.data = _envelope(code, str(detail))
    return response
