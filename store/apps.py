from django.apps import AppConfig


class StoreConfig(AppConfig):
    name = 'store'
    verbose_name = 'BookHaven Store'

    def ready(self):
        """Import signal handlers when app is ready."""
        pass  # Add signals here if needed in the future
