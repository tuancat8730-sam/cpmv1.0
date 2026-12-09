from django.apps import AppConfig


class Cfg(AppConfig):
    name = 'cpm.web'
    label = 'web'
    default_auto_field = 'django.db.models.AutoField'

    def ready(self):
        from . import labels
        labels.install()
