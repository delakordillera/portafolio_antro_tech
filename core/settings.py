"""
Django settings for core project.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _leer_env_file(ruta):
    """Carga KEY=VALUE desde un .env sin dependencias externas.

    No usamos python-dotenv a propósito: en PythonAnywhere cada paquete extra
    es un `pip install` que puede fallar en pleno deploy. Con esto, el mismo
    archivo le sirve a la web y a la consola, que es justo el punto.

    Lo que ya venga en el entorno real gana: setdefault no pisa.
    """
    if not ruta.is_file():
        return {}
    valores = {}
    for linea in ruta.read_text(encoding='utf-8').splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('#') or '=' not in linea:
            continue
        if linea.startswith('export '):
            linea = linea[len('export '):]
        clave, _, valor = linea.partition('=')
        clave = clave.strip()
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        if clave:
            valores[clave] = valor
    return valores


for _clave, _valor in _leer_env_file(BASE_DIR / '.env').items():
    os.environ.setdefault(_clave, _valor)

# SECRET_KEY: se lee de DJANGO_SECRET_KEY, que puede venir del entorno o del
# .env de la raíz del repo. Si no está, el sitio NO arranca: preferimos un
# error ruidoso a levantar en producción con la clave que estuvo publicada.
#
# Ojo con PythonAnywhere: las variables de la pestaña Web NO llegan a la
# consola. Por eso el .env es la vía recomendada: funciona en los dos lados.
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    raise ValueError(
        "DJANGO_SECRET_KEY no está configurada. Agrégala en una de estas dos:\n"
        "  1. Crea un archivo .env en la raíz del repo con DJANGO_SECRET_KEY=...\n"
        "     (funciona en la web y en la consola)\n"
        "  2. PythonAnywhere > Web > Environment variables\n"
        "     (OJO: la consola no ve esas variables)"
    )

DEBUG = os.environ.get('DJANGO_DEBUG', 'False') == 'True'

# Dirección pública del sitio. Al conectar el dominio propio, define en
# PythonAnywhere > Web > Environment variables:
#   SITIO_URL=https://tudominio.cl
#   DOMINIOS_EXTRA=tudominio.cl,www.tudominio.cl
SITIO_URL = os.environ.get('SITIO_URL', 'https://delakordillera.pythonanywhere.com').rstrip('/')
DOMINIOS_EXTRA = [d.strip() for d in os.environ.get('DOMINIOS_EXTRA', '').split(',') if d.strip()]

ALLOWED_HOSTS = ['delakordillera.pythonanywhere.com'] + DOMINIOS_EXTRA
CSRF_TRUSTED_ORIGINS = [f'https://{d}' for d in DOMINIOS_EXTRA]
if DEBUG:
    ALLOWED_HOSTS += ['127.0.0.1', 'localhost']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'axes',
    'django_otp',
    'django_otp.plugins.otp_totp',
    'django_otp.plugins.otp_static',
    'comunidad',
    'main',
    'ecommerce',
]

AUTHENTICATION_BACKENDS = [
    # axes primero: corta el login antes de revisar la contraseña si hay bloqueo
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

MIDDLEWARE = [
    'core.security.NonceMiddleware',
    'core.security.SecurityMiddleware',
    'core.security.AdminIPMiddleware',
    'core.security.RateLimitPasswordReset',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django_otp.middleware.OTPMiddleware',
    'core.security.Admin2FAMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'axes.middleware.AxesMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
                'comunidad.context_processors.notificaciones_pendientes',
                'main.context_processors.sitio',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True
USE_THOUSAND_SEPARATOR = True
THOUSAND_SEPARATOR = '.'
NUMBER_GROUPING = 3

STATIC_URL = 'static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'muro'
LOGOUT_REDIRECT_URL = 'muro'

# --- Admin IP restriction ---
# IPs allowed to access /admin/. Empty list = no restriction.
# Set via env var ADMIN_ALLOWED_IPS as comma-separated IPs.
ADMIN_ALLOWED_IPS = [
    ip.strip()
    for ip in os.environ.get('ADMIN_ALLOWED_IPS', '').split(',')
    if ip.strip()
]

# --- Email (configura en PythonAnywhere > Account > Email) ---
EMAIL_BACKEND = os.environ.get(
    'EMAIL_BACKEND',
    'django.core.mail.backends.console.EmailBackend'  # fallback: logs to console
)
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.pythonanywhere.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@delakordillera.pythonanywhere.com')

# --- Password reset ---
PASSWORD_RESET_TIMEOUT = 3600  # 1 hour to use the reset link

# --- CSP Report-Only mode ---
# Set CSP_REPORT_ONLY=True in env var to test CSP without enforcement.
# Once confirmed no legitimate resources are blocked, set to False for enforcement.
CSP_REPORT_ONLY = os.environ.get('CSP_REPORT_ONLY', 'False') == 'True'

# --- Django messages → Bootstrap alert classes ---
from django.contrib.messages import constants as message_constants
MESSAGE_TAGS = {
    message_constants.DEBUG: 'secondary',
    message_constants.INFO: 'info',
    message_constants.SUCCESS: 'success',
    message_constants.WARNING: 'warning',
    message_constants.ERROR: 'danger',
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------- Seguridad en producción ----------
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
    SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'

# --- Sesiones hardening ---
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 3600
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Lax'

# --- Validación de contraseñas ---
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 10}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# --- Límites de upload ---
DATA_UPLOAD_MAX_MEMORY_SIZE = 2097152
FILE_UPLOAD_MAX_MEMORY_SIZE = 2097152
DATA_UPLOAD_MAX_NUMBER_FILES = 5

# --- Cache persistente (rate-limiting no se pierde al reiniciar) ---
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
        'LOCATION': os.path.join(BASE_DIR, 'cache'),
    }
}

# --- Rotación de sesión al autenticar (anti-session fixation) ---
SESSION_SAVE_EVERY_REQUEST = True

# --- django-axes: brute-force protection ---
from datetime import timedelta
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_LOCK_OUT_COMBINATION = True
AXES_RESET_ON_SUCCESS = True
AXES_ENABLE_ADMIN = True
AXES_VERBOSE = True
AXES_LOCKOUT_TEMPLATE = 'locked_out.html'
AXES_ENABLED = not (os.environ.get('DJANGO_DEBUG', 'False') == 'True')

# --- Security logging ---
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOGS_DIR, exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{asctime} {levelname} {name} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'security_file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(LOGS_DIR, 'security.log'),
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'security': {
            'handlers': ['security_file'],
            'level': 'INFO',
            'propagate': True,
        },
        'axes': {
            'handlers': ['security_file'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.security': {
            'handlers': ['security_file'],
            'level': 'WARNING',
            'propagate': True,
        },
    },
}
