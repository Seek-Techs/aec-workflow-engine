from django.test import TestCase
from django.urls import reverse

class HealthEndpointTests(TestCase):
    def test_health_endpoint_confirms_database_connection(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "connected"})

    def test_health_endpoint_rejects_non_get_methods(self):
        response = self.client.post(reverse("health"))
        self.assertEqual(response.status_code, 405)
