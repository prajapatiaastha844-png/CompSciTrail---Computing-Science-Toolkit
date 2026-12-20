"""Custom DRF exception handler adhering to shared core response contracts."""

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF exceptions into the shared core error contract."""
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            "success": False,
            "message": "Request failed",
            "errors": response.data,
        }
    return response
