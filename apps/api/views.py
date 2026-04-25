"""Views for the API app."""

from django.views.generic import TemplateView


class APIExplorerView(TemplateView):
    template_name = 'api/explorer.html'
