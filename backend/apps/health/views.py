from django.db import connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET

@require_GET
def health(request):
    """Report application liveness and database connectivity separately."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return JsonResponse({"status": "ok", "database": "connected"}, status=200)
    except Exception:
        # Do not expose connection details, credentials or internal exceptions.
        return JsonResponse({"status": "degraded", "database": "unavailable"}, status=503)
