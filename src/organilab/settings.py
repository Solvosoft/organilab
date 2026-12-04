from django.urls import reverse_lazy
import os
import sys

import django
from celery.schedules import crontab
from kombu import Exchange, Queue
from pathlib import Path
from . import get_version

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/1.10/howto/deployment/checklist/
# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv(
    "SECRET_KEY", "8sko4lo%ca!0e^-i%7@6hnzxmc7l0^m040n%jy99z_e8cvmta)"
)

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv("DEBUG", "True") == "True"
GLITCHTIP_DSN = os.getenv("GLITCHTIP_DSN", None)
if not DEBUG and GLITCHTIP_DSN:
    import sentry_sdk
    from sentry_sdk import HttpTransport
    from sentry_sdk.integrations.django import DjangoIntegration

    class MyHttpTransport(HttpTransport):
        def _get_pool_options(self):
            # Ignore SSL Errors
            options = super()._get_pool_options()
            options["cert_reqs"] = "CERT_NONE"
            return options

    sentry_sdk.init(
        dsn=GLITCHTIP_DSN,
        integrations=[DjangoIntegration()],
        auto_session_tracking=False,
        traces_sample_rate=0,
        transport=MyHttpTransport,
        release=get_version(),
        environment="production",
    )

GUNICORN_BIND = os.getenv("GUNICORN_BIND", "127.0.0.1:8000")
CSRF_TRUSTED_SCHEME = os.getenv("CSRF_TRUSTED_SCHEME", "http")

if os.getenv("ALLOWED_HOSTS", ""):
    ALLOWED_HOSTS = [c for c in os.getenv("ALLOWED_HOSTS", "").split(",")]
    CSRF_TRUSTED_ORIGINS = [
        CSRF_TRUSTED_SCHEME + "://" + c
        for c in os.getenv("ALLOWED_HOSTS", "").split(",")
    ]
    CORS_ALLOWED_ORIGINS = ["http://localhost:3516"] + [
        CSRF_TRUSTED_SCHEME + "://" + c
        for c in os.getenv("ALLOWED_HOSTS", "").split(",")
    ]
else:
    ALLOWED_HOSTS = ["*"]
    CORS_ALLOW_ALL_ORIGINS = True

SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
ADMINS = ["sitio@solvosoft.com"]
# Application definition

SITE_ID = 1
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "corsheaders",
    "auth_and_perms",  # needs to start after gentelella
    "presentation",
    "django_ajax",
    "laboratory",
    "authentication",
    "academic",
    "djreservation",
    "celery",
    "rest_framework",
    "rest_framework.authtoken",
    "msds",
    "sga",
    "djgentelella.async_notification",
    "django_celery_results",
    "risk_management",
    "ambiental",
    "djgentelella",
    "djgentelella.chunked_upload",
    "api.apps.ApiConfig",
    "reservations_management",
    "django_celery_beat",
    "derb",
    "django_otp",
    "django_otp.plugins.otp_totp",
    "report",
    "pending_tasks",
    "mozilla_django_oidc",
]


IMAGE_CROPPING_JQUERY_URL = None
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "auth_and_perms.middleware.ProfileLanguageMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "mozilla_django_oidc.middleware.SessionRefresh",
    "django_otp.middleware.OTPMiddleware",
    "auth_and_perms.middleware.ImpostorMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "djreservation.middleware.ReservationMiddleware",
    "authentication.middleware.ProfileMiddleware",
    "authentication.middleware.HandleErrorMiddleware",
]

X_FRAME_OPTIONS = "SAMEORIGIN"
ROOT_URLCONF = "organilab.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.i18n",
                "django.contrib.messages.context_processors.messages",
                "authentication.context_processors.oidc_enabled",
            ],
        },
    },
]

WSGI_APPLICATION = "organilab.wsgi.application"

# Database
# https://docs.djangoproject.com/en/1.10/ref/settings/#databases


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DBNAME", "organilab"),
        "USER": os.getenv("DBUSER", "organilab_user"),
        "PASSWORD": os.getenv("DBPASSWORD", "0rg4n1l4b"),
        "HOST": os.getenv("DBHOST", "127.0.0.1"),
        "PORT": os.getenv("DBPORT", "5432"),
        "TEST": {
            "ENGINE": "django.db.backends.postgresql",
            # DBTESTNAME permite correr dos suites a la vez sin pisarse la base.
            "NAME": os.getenv("DBTESTNAME", os.getenv("DBNAME", "organilab_test")),
            "USER": os.getenv("DBUSER", "organilab_user"),
            "PASSWORD": os.getenv("DBPASSWORD", "0rg4n1l4b"),
            "HOST": os.getenv("DBHOST", "127.0.0.1"),
            "PORT": os.getenv("DBPORT", "5432"),
        },
    },
    "oldDB": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DBNAME_OLD", "oldOrganilab"),
        "USER": os.getenv("DBUSER", "organilab_user"),
        "PASSWORD": os.getenv("DBPASSWORD", "0rg4n1l4b"),
        "HOST": os.getenv("DBHOST", "127.0.0.1"),
        "PORT": os.getenv("DBPORT", "5432"),
    },
}


READONLY_DATABASE = os.getenv("READONLY_DATABASE", "default")

# TEST - DJANGO

_backends = [
    "django.contrib.auth.backends.ModelBackend",  # default
]
if os.getenv("OIDC_RP_CLIENT_ID"):
    _backends.append("authentication.oidc_backend.OrganiLabOIDCBackend")
AUTHENTICATION_BACKENDS = tuple(_backends)

# END TEST

# Password validation
# https://docs.djangoproject.com/en/1.10/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LOCALE_PATHS = [
    BASE_DIR / "locale/",
]

# Internationalization
# https://docs.djangoproject.com/en/1.10/topics/i18n/

LANGUAGE_CODE = "es"
LANGUAGES = [
    ("en", "English"),
    ("es", "Español"),
]

TIME_ZONE = "America/Costa_Rica"

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/1.10/howto/static-files/

STATIC_URL = os.getenv("STATIC_URL", "/static/")
STATIC_ROOT = os.getenv("STATIC_ROOT", "/run/static/")

MEDIA_URL = os.getenv("MEDIA_URL", "/media/")
MEDIA_ROOT = os.getenv("MEDIA_ROOT", str(BASE_DIR.parent / "media/"))
TINYMCE_UPLOAD_PATH = Path(MEDIA_ROOT) / "editorupload/"

FIXTURE_DIRS = os.getenv("FIXTURE_DIRS", str(BASE_DIR.parent / "fixtures/")).split(",")

# La documentación vive en un repositorio aparte (Solvosoft/organilab_docs). Solo la
# suite Selenium escribe acá: deja los PNG en <DOCS_SOURCE_DIR>/_static/ y los GIF en
# _static/gif/ (ver organilab_test/tests/base.py). El default asume el repo clonado al
# lado de este; en otro layout se fija DOCS_STATIC_DIR.
DOCS_SOURCE_DIR = os.getenv(
    "DOCS_STATIC_DIR", str(BASE_DIR.parent.parent / "organilab_docs" / "source")
)

# Authentication settings
LOGIN_REDIRECT_URL = reverse_lazy("pending_tasks:view_task")
LOGOUT_REDIRECT_URL = reverse_lazy("index")

# Email development settings
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "sitio@organilab.org")
# EMAIL_HOST = "localhost"
# EMAIL_PORT = "1025"

# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

SERVER_EMAIL = os.getenv("SERVER_EMAIL", "sitio@organilab.org")
# Las variables de entorno son las mismas en las dos formas. Con MAILERS
# definido, Django no admite los EMAIL_* (que retira en 2028).
if django.VERSION >= (6, 1):
    MAILERS = {
        "default": {
            "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
            "OPTIONS": {
                "host": os.getenv("EMAIL_HOST", "localhost"),
                "port": os.getenv("EMAIL_PORT", "1025"),
                "username": os.getenv("EMAIL_HOST_USER", None),
                "password": os.getenv("EMAIL_HOST_PASSWORD", None),
                "use_tls": os.getenv("EMAIL_USE_TLS", "False").lower() == "true",
            },
        },
    }
else:
    EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "False").lower() == "true"
    EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")  # mail service smtp
    EMAIL_PORT = os.getenv("EMAIL_PORT", "1025")
    EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", None)  # a real email
    # the password of the real email
    EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", None)
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"

# Username to reassign audit trail (LogEntry/ObjectLogChange) to when a User is deleted.
# If unset or the user doesn't exist, deletion proceeds without reassignment (history is lost).
DELETED_USER_SENTINEL_USERNAME = os.getenv(
    "DELETED_USER_SENTINEL_USERNAME", "solvoadmin"
)

# Los logs sin usuario autenticado (registro por QR) se atribuyen al mismo
# centinela que conserva la traza al borrar usuarios.
GT_HISTORY_ANONYMOUS_USERNAME = DELETED_USER_SENTINEL_USERNAME

# Celery settings
BROKER_URL = os.getenv("BROKER_URL", "amqp://guest:guest@localhost:5672/organilabvhost")
CELERY_TIMEZONE = TIME_ZONE
CELERY_MODULE = "organilab.celery"
CELERY_RESULT_BACKEND = "django-db"
CELERY_CACHE_BACKEND = "django-cache"
# os.getenv('CELERY_RESULT_BACKEND', 'amqp://guest:guest@localhost:5672/organilabvhost')
CELERY_ACCEPT_CONTENT = ["application/json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"

# Colas quorum, replicadas entre los nodos del broker.
#
# Una cola CLASICA vive en el nodo donde se declaro y muere con el: en un
# RabbitMQ en cluster, perder ese nodo se lleva por delante las tareas
# encoladas y las que estuvieran en vuelo. Una quorum se replica por Raft entre
# los miembros, que es lo unico que hace que el cluster sirva de algo.
#
# OJO CON LOS NOMBRES. `organilab/celery.py` llama a config_from_object SIN
# `namespace="CELERY"`, asi que Celery NO reconoce los nombres modernos tipo
# CELERY_TASK_QUEUES: hay que usar los heredados que si mapea
# (CELERY_QUEUES -> task_queues, CELERY_DEFAULT_QUEUE -> task_default_queue).
# Y en minuscula tampoco valdria, porque Django solo copia del modulo de
# settings los nombres en MAYUSCULA. Equivocarse aqui NO da ningun error:
# simplemente deja la configuracion sin aplicar y las colas salen clasicas.
# Es el mismo tropiezo que ya documenta test_settings.py con
# CELERY_ALWAYS_EAGER. Se comprueba de verdad con:
#     rabbitmqctl list_queues name type
CELERY_DEFAULT_QUEUE = "celery"
CELERY_QUEUES = (
    Queue(
        CELERY_DEFAULT_QUEUE,
        Exchange(CELERY_DEFAULT_QUEUE),
        routing_key=CELERY_DEFAULT_QUEUE,
        queue_arguments={"x-queue-type": "quorum"},
    ),
)
# Sin confirmacion de publicacion, `.delay()` devuelve el control en cuanto el
# mensaje sale del socket: si el nodo cae en ese instante, la tarea se pierde
# sin que nadie se entere. Con confirm_publish el publish espera el ack del
# broker.
BROKER_TRANSPORT_OPTIONS = {"confirm_publish": True}
# Cache. Por defecto la tabla en Postgres, que es lo que hace que el repo
# arranque en local sin ninguna infraestructura extra. Con CACHE_URL puesta se
# usa Redis, que es como corre en el cluster.
#
# En el cluster la URL trae el USUARIO ACL del tenant, no la contrasena de
# administracion: redis://<slug>:<pass>@redis:6379/0. Ese usuario solo puede
# tocar claves bajo su propio prefijo.
#
# CACHE_KEY_PREFIX es la otra mitad del aislamiento y NO es opcional cuando hay
# ACL: django-redis compone las claves como <KEY_PREFIX>:<version>:<clave>, asi
# que con el slug quedan `<slug>:1:...` y casan con el patron `~<slug>:*` que el
# ACL concede. Sin prefijo, TODA operacion de cache falla con NOPERM.
#
# Y ojo con cache.clear(): django-redis lo implementa con FLUSHDB, que esta en
# @dangerous y el ACL deniega. Para invalidar por lotes va delete_pattern(),
# que usa SCAN.
CACHE_URL = os.getenv("CACHE_URL", "")

if CACHE_URL:
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": CACHE_URL,
            "KEY_PREFIX": os.getenv("CACHE_KEY_PREFIX", ""),
            "TIMEOUT": int(os.getenv("CACHE_TIMEOUT", "300")),
            "OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"},
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "my_cache_table",
        }
    }
# Widgets de mapa de djgentelella (MapPointInput/GTPointField): carga Leaflet
# en las páginas base. Nominatim exige un Referer válido para la búsqueda.
DEFAULT_JS_IMPORTS = {
    "use_maps": True,
}

ACCOUNT_ACTIVATION_DAYS = 2

ASYNC_NOTIFICATION_BACKEND = (
    "djgentelella.async_notification.backends.celery.CeleryBackend"
)
CELERY_MODULE = "organilab.celery"

CELERYBEAT_SCHEDULE = {
    # Drena la cola de correos (enqueued=True) de djgentelella.async_notification;
    # conserva la semántica del viejo send_daily de async-notifications 0.2.
    "send_daily_emails": {
        "task": "presentation.tasks.process_email_notifications",
        "schedule": crontab(minute=2, hour=0),
    },
    "check_product_limits": {
        "task": "laboratory.tasks.notify_about_product_limit_reach",
        "schedule": crontab(minute=50, hour=6),
    },
    "create_precursor_reports": {
        "task": "laboratory.tasks.create_precursor_reports",
        "schedule": crontab(minute=2, hour=0, day_of_month=1),
    },
    "register_maximum_object_stock_per_day": {
        "task": "laboratory.tasks.add_maximum_object_stock_per_day",
        "schedule": crontab(minute=30, hour=6),
    },
    "shel_object_expiration_email": {
        "task": "laboratory.tasks.send_expiration_email",
        "schedule": crontab(minute=0, hour=7),
    },
    "create_establishment_logs": {
        "task": "risk_management.tasks.create_establishment_reports",
        "schedule": crontab(minute=0, hour=7),
    },
    "remove_relation_organization_laboratory": {
        "task": "laboratory.tasks.remove_relation_organization_laboratory",
        "schedule": crontab(minute=0, hour=6),
    },
    "send_iper_update_reminders": {
        "task": "risk_management.tasks.send_iper_update_reminders",
        "schedule": crontab(minute=0, hour=8),
    },
    "check_consumption_anomalies": {
        "task": "ambiental.tasks.check_consumption_anomalies",
        "schedule": crontab(minute=0, hour=6, day_of_month=2),
    },
    # Calibraciones, verificaciones y mantenimientos de equipos por vencer (ISO 17025).
    "check_equipment_due_activities": {
        "task": "laboratory.tasks.check_equipment_due_activities",
        "schedule": crontab(minute=10, hour=7),
    },
}

INTERNAL_IPS = ("127.0.0.1",)
CKEDITOR_IMAGE_BACKEND = "pillow"
CKEDITOR_CONFIGS = {
    "default": {
        "height": 500,
        "width": "auto",
    },
}
ASYNC_SMTP_DEBUG = False

DATE_INPUT_FORMATS = ["%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y"]

DATE_FORMAT = "d/m/Y"

DATETIME_INPUT_FORMATS = [
    "%d/%m/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M %p",
    "%Y/%m/%d %H:%M %A",
    "%Y-%m-%d %H:%M %p",
    "%Y-%m-%d %H:%M",
    "%m/%d/%Y %H:%M",
    "%d/%m/%Y %H:%M",
    "%d/%m/%y %H:%M",
    "%d/%m/%Y %H:%M:%S",
    # Formato que escribe el DateTimeInput de djgentelella cuando el widget se
    # crea con el inglés activo: toma formats.get_format(...)[0] del idioma
    # activo y en `en` es ISO con segundos. Los widgets de Meta.widgets se
    # crean al importar el formulario, así que basta con que la primera
    # petición tras arrancar (la que carga URLconf y vistas) sea en inglés para
    # que todas las reservas fallen en el serializer con "formato erróneo".
    "%Y-%m-%d %H:%M:%S",
]


DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

GT_GROUP_MODEL = "auth_and_perms.models.Rol"
DEFAULT_BUSSINESS = int(os.getenv("DEFAULT_BUSSINESS", 1))
DEFAULT_ENTITY = int(os.getenv("DEFAULT_ENTITY", 1))
DEFAULT_ORG_PK = int(os.getenv("DEFAULT_ORG_PK", 0))
DEFAULT_ROL_NAME = os.getenv("DEFAULT_ROL_NAME", "")
DEFAULT_SUCCESS_BCCR = 0

REST_FRAMEWORK = {
    # Use Django's standard `django.contrib.auth` permissions,
    # or allow read-only access for unauthenticated users.
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.LimitOffsetPagination",
    "PAGE_SIZE": 100,
}

DJANGO_LOG_LEVEL = os.getenv("DJANGO_LOG_LEVEL", "INFO")
DEFAULT_LOGGER_NAME = "organilab"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "require_debug_false": {
            "()": "django.utils.log.RequireDebugFalse",
        },
        "require_debug_true": {
            "()": "django.utils.log.RequireDebugTrue",
        },
    },
    "formatters": {
        "console": {
            "format": "{levelname} {asctime} {pathname} - line {lineno}: {message}",
            "style": "{",
        },
        "json": {
            "format": '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}',
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "stream": sys.stdout,
            "formatter": "json",
        },
        "mail_admins": {
            "level": "ERROR",
            "filters": ["require_debug_false"],
            "class": "django.utils.log.AdminEmailHandler",
        },
    },
    "loggers": {
        DEFAULT_LOGGER_NAME: {
            "handlers": ["console"],
            "level": DJANGO_LOG_LEVEL,
            "propagate": True,
        },
        "django": {
            "handlers": ["console", "mail_admins"],
            "level": DJANGO_LOG_LEVEL,
            "propagate": True,
        },
        "mozilla_django_oidc": {
            "handlers": ["console"],
            "level": "DEBUG",
        },
        "authentication": {
            "handlers": ["console"],
            "level": "DEBUG",
        },
        "celery": {
            "handlers": ["console"],
            "level": DJANGO_LOG_LEVEL,
        },
        "organilab_celery": {
            "handlers": ["console"],
            "level": DJANGO_LOG_LEVEL,
        },
    },
}

if not DEBUG:
    USE_X_FORWARDED_HOST = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DEFAULT_SHELF_ULIMIT = 0
DEFAULT_MIN_QUANTITY = 0.0000001
DEFAULT_CONVERSION_DECIMAL_ROUND = 4

DJANGO_ASETTINGS_MODULE = "organilab.asettings"

GUNICORN_ASGI_APP = "organilab.asgi:application"
GUNICORN_WSGI_APP = "organilab.wsgi:application"
GUNICORN_WORKERS = 1 if DEBUG else 2
GUNICORN_WORKER_CLASS = "sync"
GUNICORN_USER = os.getenv("GUNICORN_USER", "organilab")
GUNICORN_GROUP = os.getenv("GUNICORN_GROUP", "organilab")

UVICORN_BIND = os.getenv("UVICORN_BIND", "127.0.0.1:9922")
UVICORN_WORKER = 1 if DEBUG else 2
UVICORN_WORKER_CLASS = (
    "djgentelella.firmador_digital.config.asgi_worker.DjgentelellaUvicornWorker"
)


FIRMADOR_WS = os.getenv("FIRMADOR_WS", "ws://%s/async/" % UVICORN_BIND)
FIRMADOR_WS_URL = FIRMADOR_WS + "sign_document"
FIRMADOR_DOMAIN = os.getenv("FIRMADOR_DOMAIN", "http://localhost:9001")
FIRMADOR_VALIDA_URL = FIRMADOR_DOMAIN + "/valida/"
FIRMADOR_SIGN_URL = FIRMADOR_DOMAIN + "/firma/firme"
FIRMADOR_SIGN_COMPLETE = FIRMADOR_DOMAIN + "/firma/completa"
FIRMADOR_DELETE_FILE_URL = FIRMADOR_DOMAIN + "/firma/delete"


def _read_maybe_file(value):
    """`file:///ruta` -> contenido del archivo (un secreto montado)."""
    if value and value.startswith("file://"):
        with open(value.removeprefix("file://"), encoding="utf-8") as fh:
            return fh.read().strip()
    return value


# Token Bearer de esta instancia contra firmador-api (djgentelella >= 0.6.3 lo
# envía en cada llamada como `Authorization: Bearer <token>`). Acepta el token
# directo o `file:///ruta`. Vacío = sin cabecera, para un firmador sin API_TOKEN.
FIRMADOR_TOKEN = _read_maybe_file(os.getenv("FIRMADOR_TOKEN", ""))
REGISTER_DEFAULT_USER_API = False

TINYMCE_UPLOAD_PATH = "editorupload/"

# --- WSO2 OIDC ---
_WSO2_BASE = os.getenv("OIDC_WSO2_BASE_URL", "https://localhost:9443")
OIDC_RP_CLIENT_ID = os.getenv("OIDC_RP_CLIENT_ID", "")
OIDC_RP_CLIENT_SECRET = os.getenv("OIDC_RP_CLIENT_SECRET", "")
OIDC_OP_AUTHORIZATION_ENDPOINT = os.getenv(
    "OIDC_OP_AUTHORIZATION_ENDPOINT", f"{_WSO2_BASE}/oauth2/authorize"
)
OIDC_OP_TOKEN_ENDPOINT = os.getenv(
    "OIDC_OP_TOKEN_ENDPOINT", f"{_WSO2_BASE}/oauth2/token"
)
OIDC_OP_USER_ENDPOINT = os.getenv(
    "OIDC_OP_USER_ENDPOINT", f"{_WSO2_BASE}/oauth2/userinfo"
)
OIDC_OP_JWKS_ENDPOINT = os.getenv("OIDC_OP_JWKS_ENDPOINT", f"{_WSO2_BASE}/oauth2/jwks")
OIDC_OP_LOGOUT_ENDPOINT = os.getenv(
    "OIDC_OP_LOGOUT_ENDPOINT", f"{_WSO2_BASE}/oidc/logout"
)
OIDC_RP_SIGN_ALGO = os.getenv("OIDC_RP_SIGN_ALGO", "RS256")
OIDC_RP_SCOPES = "openid email profile"
OIDC_VERIFY_SSL = os.getenv("OIDC_VERIFY_SSL", "True").lower() == "true"
OIDC_USE_PKCE = os.getenv("OIDC_USE_PKCE", "False").lower() == "true"
OIDC_PKCE_METHOD = "S256"
ALLOW_LOGOUT_GET_METHOD = True
OIDC_STORE_ID_TOKEN = True
OIDC_STORE_ACCESS_TOKEN = True
OIDC_OP_LOGOUT_URL_METHOD = "authentication.views.oidc_logout_url"
OIDC_POST_LOGOUT_REDIRECT_URL = os.getenv("OIDC_POST_LOGOUT_REDIRECT_URL", "")

# Capacitation
# El micrositio de capacitación ya no se empaqueta en la imagen: se publica desde
# Solvosoft/organilab_docs (Sphinx lo copia a la raíz del build vía html_extra_path).
# En despliegue se sobreescribe con la env var si se sirve desde otro dominio.
CAPACITATION_URL = os.getenv(
    "CAPACITATION_URL", "https://organilab.readthedocs.io/en/latest/capacitacion/"
)

# Reglas de alerta de djgentelella.alerts (presentation.alerts es la fachada).
GT_ALERTS_RULE_MODEL = "presentation.AlertRule"
