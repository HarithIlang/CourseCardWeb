"""Settings for the CourseCard project.
Every setting is explained at https://docs.djangoproject.com/en/6.1/ref/settings/"""

from pathlib import Path

# The project folder, so other paths can be written like BASE_DIR / 'templates'
BASE_DIR = Path(__file__).resolve().parent.parent

# Development settings, not safe for a public website. Before going public, see
# https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/
# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-&=-25v)wyzvf3r-)_e%4wnggb(ew^g6=$ttiqw#%9ge!r(24go'
# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True
ALLOWED_HOSTS = []

# The parts of Django the project uses, plus our own app
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'coursecardwebapp',
]

# Built-in steps every request passes through (sessions, the CSRF check, logins, security headers and more)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'coursecardwebproj.urls'   # the main address list

# Templates: our templates folder; the 'request' line lets templates see which page is open (used to underline its tab)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'coursecardwebproj.wsgi.application'

# Database: one SQLite file in the project folder
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}

# Password rules checked on Sign up: not too like the username, at least 8 characters, not too common, not only numbers
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Language and time
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/New_York'  # New York time, so "today" changes at midnight for CSI students
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, images): kept in the static folder, shown at /static/
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Email: the console backend prints emails in the terminal instead of sending them
MAILERS = {'default': {'BACKEND': 'django.core.mail.backends.console.EmailBackend'}}

# Logging in and out: where Django sends people
LOGIN_URL = 'login'           # where visitors go when they open a page that needs them to log in
LOGIN_REDIRECT_URL = 'today'  # where to go right after logging in
LOGOUT_REDIRECT_URL = 'home'  # where to go right after logging out