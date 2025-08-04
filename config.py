# config.py

import os

# --- Безопасность ---
SECRET_KEY = os.getenv('SECRET_KEY', 'super-secret-key-12345')   # Поменяй на свой в проде!

# --- CSRF (если используешь flask-wtf) ---
WTF_CSRF_ENABLED = True

# --- Пути к данным ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_FOLDER = os.path.join(BASE_DIR, 'data')
BACKUP_FOLDER = os.path.join(DATA_FOLDER, 'backup')

# --- Flask ---
DEBUG = True
TESTING = False

# --- Локализация (если нужна поддержка мультиязычности) ---
LANGUAGES = ['ru', 'en']

# --- Email/SMTP (если решишь добавить рассылку) ---
# MAIL_SERVER = 'smtp.yandex.ru'
# MAIL_PORT = 465
# MAIL_USE_SSL = True
# MAIL_USERNAME = os.getenv('MAIL_USERNAME', '')
# MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', '')

# --- Логирование (можно интегрировать loguru, logging, Sentry и т.д.) ---
LOG_FILE = os.path.join(DATA_FOLDER, 'log.txt')

# --- Ограничения на размер файлов (для загрузки изображений и т.п.) ---
MAX_CONTENT_LENGTH = 2 * 1024 * 1024   # 2 МБ


