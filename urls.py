from django.http import JsonResponse
from django.urls import path
from django.views import View

from ping_app.models import Ping


class HealthView(View):
    async def get(self, request):
        ping = await Ping.objects.acreate()
        fetched = await Ping.objects.aget(pk=ping.pk)
        return JsonResponse({"status": "ok", "ping_id": fetched.pk})


urlpatterns = [
    path("health/", HealthView.as_view()),
]

