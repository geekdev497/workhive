from django.apps import AppConfig


class WorkhiveConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'workhive'

    def ready(self):
        import workhive.signals # Load signals
