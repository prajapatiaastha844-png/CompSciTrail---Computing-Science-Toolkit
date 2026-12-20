"""Standardized API response helpers for shared contracts."""

from rest_framework.response import Response
from rest_framework import status


def success_response(data=None, message="OK", status_code=status.HTTP_200_OK):
    """Return a uniform success envelope."""
    return Response(
        {
            "success": True,
            "message": message,
            "data": data,
        },
        status=status_code,
    )


def error_response(message="Error", errors=None, status_code=status.HTTP_400_BAD_REQUEST):
    """Return a uniform error envelope."""
    return Response(
        {
            "success": False,
            "message": message,
            "errors": errors,
        },
        status=status_code,
    )
