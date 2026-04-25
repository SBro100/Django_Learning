from abc import ABC, abstractmethod


class BaseDemo(ABC):
    """Base class for all interactive demos."""

    def __init__(self, module):
        self.module = module

    @abstractmethod
    def get_template_name(self):
        """Return the template for this demo."""
        pass

    @abstractmethod
    def get_context(self):
        """Return context data for the template."""
        pass

    @abstractmethod
    def process_input(self, data):
        """Process user input and return result."""
        pass

    def render(self, request):
        """Render the demo."""
        if request.method == 'POST':
            return self.process_input(request.POST)
        return {
            'template': self.get_template_name(),
            'context': self.get_context(),
        }
