"""
Django settings for eventos_deportivos project.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-ikph29(foq-bcvd&130m7bzi5!68u00ytcy=%g5s%6!^c*14j$',
)

DEBUG = os.environ.get('DEBUG', '1') in ('1', 'true', 'True')

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1,0.0.0.0,nodo-presentacion,nodo-negocio').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'eventos',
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

ROOT_URLCONF = 'eventos_deportivos.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'eventos_deportivos.wsgi.application'

if os.environ.get('DB_ENGINE') == 'postgresql':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME', 'eventos_db'),
            'USER': os.environ.get('DB_USER', 'eventos_user'),
            'PASSWORD': os.environ.get('DB_PASSWORD', 'eventos_pass'),
            'HOST': os.environ.get('DB_HOST', 'nodo-datos'),
            'PORT': os.environ.get('DB_PORT', '5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es-es'
TIME_ZONE = 'America/Guayaquil'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Configuración de simulación distribuida N-Capas en 3 nodos
DISTRIBUTED_3_NODES = os.environ.get('DISTRIBUTED_3_NODES', '0') in ('1', 'true', 'True')
NODE_NAME = os.environ.get('NODE_NAME', 'nodo-local')
NODE_ROLE = os.environ.get('NODE_ROLE', 'MONOLITO')
NEGOCIO_URL = os.environ.get('NEGOCIO_URL', 'http://nodo-negocio:8001')
DATA_NODE_NAME = os.environ.get('DATA_NODE_NAME', 'nodo-datos')

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'capa': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'capa',
        },
    },
    'loggers': {
        'eventos': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
