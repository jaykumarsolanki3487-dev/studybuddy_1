# Path library import kar rahe hain — file locations ke liye
from pathlib import Path

# PROJECT KA ADDRESS — Django khud dhundh leta hai apna folder
BASE_DIR = Path(__file__).resolve().parent.parent

# SECRET PASSWORD — Django ki security ke liye, kisi ko mat batana!
SECRET_KEY = 'django-insecure-=(&tct75tpm=wle-tzt(t@@=w^84es2kcfet@s79u#6&@0@6-p'

# DEBUG MODE — True matlab errors screen pe dikhao (sirf development mein)
# Live website pe False karna hoga
DEBUG = True

# Kaun kaun se domains pe website chalegi — abhi sirf localhost
ALLOWED_HOSTS = []

# YE SAB APPS USE HO RAHE HAIN HAMARE PROJECT MEIN
INSTALLED_APPS = [
    'django.contrib.admin',      # Admin panel
    'django.contrib.auth',       # Login/Logout system
    'django.contrib.contenttypes',  # Database content types
    'django.contrib.sessions',   # User sessions
    'django.contrib.messages',   # Flash messages
    'django.contrib.staticfiles', # CSS/JS files
    'core',                      # HAMARA APNA APP!
]

# SECURITY GUARDS — har request ko check karte hain
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',      # Basic security
    'django.contrib.sessions.middleware.SessionMiddleware', # Session handle karo
    'django.middleware.common.CommonMiddleware',           # Common checks
    'django.middleware.csrf.CsrfViewMiddleware',          # Form security
    'django.contrib.auth.middleware.AuthenticationMiddleware', # Login check
    'django.contrib.messages.middleware.MessageMiddleware',    # Messages
    'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Click protection
]

# URLS KI MAIN FILE KAUN SI HAI
ROOT_URLCONF = 'studybuddy.urls'

# HTML TEMPLATES KI SETTINGS
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],         # Extra template folders
        'APP_DIRS': True,   # App ke andar templates dhundho
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# MAIN SERVER FILE
WSGI_APPLICATION = 'studybuddy.wsgi.application'

# DATABASE SETTINGS — SQLite use kar rahe hain (free, laptop pe saved)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Database type
        'NAME': BASE_DIR / 'db.sqlite3',          # Database file ka naam
    }
}

# PASSWORD RULES — strong password banana zaroori hai
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
        # Password username jaisa nahi hona chahiye
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        # Password kam se kam 8 characters ka hona chahiye
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
        # Common passwords jaise '123456' allowed nahi
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
        # Sirf numbers wala password allowed nahi
    },
]

# LANGUAGE — English
LANGUAGE_CODE = 'en-us'

# TIME ZONE
TIME_ZONE = 'UTC'

# HINDI/MULTILINGUAL SUPPORT ON
USE_I18N = True

# TIMEZONE SUPPORT ON
USE_TZ = True

# CSS/JS FILES KA FOLDER
STATIC_URL = 'static/'

# AGAR BINA LOGIN KE KOI PAGE KHOLE — LOGIN PAGE PE BHEJO
LOGIN_URL = '/login/'

# LOGIN HONE KE BAAD HOME PAGE PE BHEJO
LOGIN_REDIRECT_URL = '/'

# File upload folder settings
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
