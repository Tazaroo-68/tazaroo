# app/utils.py

import json
import os
import shutil
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FOLDER = os.path.join(BASE_DIR, 'data')
BACKUP_FOLDER = os.path.join(DATA_FOLDER, 'backup')
LOG_FILE = os.path.join(DATA_FOLDER, 'log.txt')

DEFAULT_FILES = {
    'users.json': [],
    'tests.json': [],
    'results.json': []
}

def ensure_data_files():
    """
    Проверяет наличие всех необходимых файлов и папок данных, создает если их нет.
    """
    os.makedirs(DATA_FOLDER, exist_ok=True)
    os.makedirs(BACKUP_FOLDER, exist_ok=True)
    for fname, empty_val in DEFAULT_FILES.items():
        fpath = os.path.join(DATA_FOLDER, fname)
        if not os.path.exists(fpath):
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(empty_val, f, ensure_ascii=False, indent=2)

def load_data(filename):
    """
    Загружает данные из json-файла (список или словарь).
    """
    fpath = os.path.join(DATA_FOLDER, filename)
    if not os.path.exists(fpath):
        ensure_data_files()
    with open(fpath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_data(filename, data):
    """
    Сохраняет данные в json-файл, делает бэкап предыдущей версии и записывает лог.
    """
    fpath = os.path.join(DATA_FOLDER, filename)
    # Бэкап
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(BACKUP_FOLDER, f'{filename}.{timestamp}.bak')
    if os.path.exists(fpath):
        shutil.copy2(fpath, backup_path)
    # Сохраняем новые данные
    with open(fpath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    # Пишем в лог
    log(f'[{timestamp}] {filename} updated ({len(str(data))} bytes)')

def log(message):
    """
    Добавляет строку в log.txt.
    """
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f'{datetime.now().isoformat()} | {message}\n')

def generate_id(data):
    """
    Генерирует уникальный id для новой записи (автоинкремент).
    """
    if not data:
        return 1
    return max(item.get('id', 0) for item in data) + 1

def find_by_key(data, key, value):
    """
    Ищет первый объект со значением key == value (в списке словарей).
    """
    return next((item for item in data if item.get(key) == value), None)

def email_exists(email):
    """
    Проверяет уникальность email среди пользователей.
    """
    users = load_data('users.json')
    return any(u['email'].lower() == email.lower() for u in users)

def update_last_modified(filename):
    """
    Обновляет метку времени последнего изменения файла.
    """
    fpath = os.path.join(DATA_FOLDER, filename)
    now = datetime.now().isoformat()
    os.utime(fpath, (datetime.now().timestamp(), datetime.now().timestamp()))
    log(f'Файл {filename} обновлён в {now}')

# Гарантируем, что структура есть при импорте модуля
ensure_data_files()
