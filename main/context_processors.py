from django.conf import settings


def sitio(request):
    """Dirección pública del sitio para canonical y vista previa en redes."""
    return {'sitio_url': settings.SITIO_URL}
