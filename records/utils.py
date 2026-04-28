from django.http import HttpResponseForbidden
from .models import ActivityLog


def get_client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0]
    return request.META.get("REMOTE_ADDR")


def log_activity(request, action, details="", record=None):
    ActivityLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        record=record,
        action=action,
        details=details,
        ip_address=get_client_ip(request),
    )


def require_record_access(request, record):
    if not record.is_owner(request.user):
        log_activity(
            request,
            "UNAUTHORIZED_ACCESS_ATTEMPT",
            f"Attempted access to patient record {record.pk}",
            record,
        )
        return HttpResponseForbidden("You are not allowed to access this record.")
    return None