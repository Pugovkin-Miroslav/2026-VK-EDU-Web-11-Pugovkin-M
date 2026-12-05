from os import getenv
from pathlib import Path
from sys import argv

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DJANGO_ENV = getenv('DJANGO_ENV')

if DJANGO_ENV != 'docker':
    load_dotenv(BASE_DIR / '.env.local')


def required_env(name: str) -> str:
    value = getenv(name)
    if not value:
        raise ImproperlyConfigured(f'Set the {name} environment variable.')
    return value


SECRET_KEY = required_env('DJANGO_SECRET_KEY')
DEBUG = getenv('DJANGO_DEBUG', 'false').strip().lower() in {'1', 'true', 'yes', 'on'}
DEBUG_TOOLBAR_ENABLED = DEBUG and 'test' not in argv and getenv('PYTEST_VERSION') is None
ALLOWED_HOSTS = [
    host.strip()
    for host in getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
    if host.strip()
]


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
    'questions',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

if DEBUG_TOOLBAR_ENABLED:
    INSTALLED_APPS.append('debug_toolbar')
    MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')
    INTERNAL_IPS = ['127.0.0.1', '::1']
    if DJANGO_ENV == 'docker':
        DEBUG_TOOLBAR_CONFIG = {
            'SHOW_TOOLBAR_CALLBACK': 'application.debug.show_toolbar_in_docker',
        }

ROOT_URLCONF = 'application.urls'
CSRF_FAILURE_VIEW = 'questions.views.csrf_failure'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'questions.context_processors.sidebar',
            ],
        },
    },
]

WSGI_APPLICATION = 'application.wsgi.application'


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': required_env('POSTGRES_DB'),
        'USER': required_env('POSTGRES_USER'),
        'PASSWORD': required_env('POSTGRES_PASSWORD'),
        'HOST': required_env('DB_HOST'),
        'PORT': required_env('DB_PORT'),
    }
}


REDIS_HOST = getenv('REDIS_HOST', '127.0.0.1')
REDIS_PORT = getenv('REDIS_PORT', '6379')
REDIS_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}'
REDIS_CACHE_DB = getenv('REDIS_CACHE_DB', '0')
REDIS_BROKER_DB = getenv('REDIS_BROKER_DB', '1')
REDIS_BEAT_DB = getenv('REDIS_BEAT_DB', '2')

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': f'{REDIS_URL}/{REDIS_CACHE_DB}',
        'TIMEOUT': 600,
    }
}

CELERY_BROKER_URL = f'{REDIS_URL}/{REDIS_BROKER_DB}'
CELERY_REDBEAT_REDIS_URL = f'{REDIS_URL}/{REDIS_BEAT_DB}'
CELERY_RESULT_BACKEND = CELERY_REDBEAT_REDIS_URL
CELERY_BEAT_SCHEDULER = 'redbeat.RedBeatScheduler'
CELERY_BEAT_SCHEDULE = {
    'refresh-popular-tags': {
        'task': 'questions.tasks.refresh_popular_tags',
        'schedule': 5 * 60,
    },
    'refresh-best-members': {
        'task': 'questions.tasks.refresh_best_members',
        'schedule': 5 * 60,
    },
}


CENTRIFUGO_PUBLISH_URL = getenv('CENTRIFUGO_PUBLISH_URL', 'http://127.0.0.1:8001/api/publish')
CENTRIFUGO_API_KEY = required_env('CENTRIFUGO_API_KEY')
CENTRIFUGO_TOKEN_SECRET = required_env('CENTRIFUGO_TOKEN_SECRET')

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = getenv('EMAIL_HOST', '127.0.0.1')
EMAIL_PORT = int(getenv('EMAIL_PORT', '1025'))
EMAIL_USE_TLS = getenv('EMAIL_USE_TLS', 'false').strip().lower() in {'1', 'true', 'yes', 'on'}
EMAIL_HOST_USER = getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = getenv('DEFAULT_FROM_EMAIL', 'noreply@example.test')
SITE_URL = getenv('SITE_URL', 'http://localhost:8000').rstrip('/')

LOGIN_URL = 'core:login'
LOGIN_REDIRECT_URL = 'questions:index'
LOGOUT_REDIRECT_URL = 'questions:index'

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


LANGUAGE_CODE = 'ru'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'static'
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
