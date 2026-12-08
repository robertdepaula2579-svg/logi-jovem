from django.apps import AppConfig


class CatalogoConfig(AppConfig):
    name = 'catalogo'

    def ready(self):
        import catalogo.signals
