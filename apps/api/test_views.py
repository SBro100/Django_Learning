"""Tests for the API explorer view."""

from django.test import TestCase


class APIExplorerViewTests(TestCase):
    """Tests for GET /api/ (APIExplorerView)."""

    def test_loads_template_page(self):
        resp = self.client.get('/api/')
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'api/explorer.html')

    def test_returns_200(self):
        resp = self.client.get('/api/')
        self.assertEqual(resp.status_code, 200)
