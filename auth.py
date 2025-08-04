# app/auth.py

from functools import wraps
from flask import session, redirect, url_for, flash, request
from .utils import load_data, save_data, log
import re
import hashlib
from datetime import datetime, timedelta

MAX_ATTEMPTS = 5
BLOCK_TIME = timedelta(minutes=5)

def hash_password(password):
    """
    Хэширует пароль через SHA-256.
    (Для реальных проектов лучше использовать bcrypt, argon2 и salt.)
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def authenticate_user(email, password):
    """
    Проверка логина пользователя.
    Хэширует пароль для сравнения.
    Проверяет блокировку по количеству попыток.
    """
    users = load_data('users.json')
    # Проверка блокировки (по IP или email)
    block_info = session.get('block_info', {})
    now = datetime.now()
    if block_info and block_info.get('email') == email:
        if block_info.get('blocked_until') and now < datetime.fromisoformat(block_info['blocked_until']):
            flash('Слишком много неудачных попыток. Попробуйте позже.', 'danger')
            return None

    for user in users:
        if user['email'].lower() == email.lower() and user['password'] == hash_password(password):
            session.pop('block_info', None)  # сбрасываем блокировку при успешном входе
            return user

    # Неудачная попытка
    attempts = block_info.get('attempts', 0) + 1 if block_info.get('email') == email else 1
    block_info = {
        'email': email,
        'attempts': attempts,
        'last_attempt': now.isoformat()
    }
    if attempts >= MAX_ATTEMPTS:
        block_info['blocked_until'] = (now + BLOCK_TIME).isoformat()
        flash('Слишком много неудачных попыток. Вход заблокирован на 5 минут.', 'danger')
        log(f'BLOCK: {email} (до {block_info["blocked_until"]})')
    else:
        flash(f'Неверный email или пароль. Попытка {attempts} из {MAX_ATTEMPTS}.', 'warning')
    session['block_info'] = block_info
    return None

def login_required(role=None):
    """
    Декоратор: требует авторизацию пользователя.
    Если задана роль — проверяет соответствие ('admin', 'user', ...)
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = session.get('user')
            if not user:
                flash('Войдите в систему для доступа к этой странице.', 'warning')
                return redirect(url_for('main.login', next=request.path))
            if role and user.get('role') != role:
                flash('Недостаточно прав для доступа.', 'danger')
                return redirect(url_for('main.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def is_valid_email(email):
    """
    Простейшая проверка валидности email.
    """
    pattern = r'^[^@]+@[^@]+\.[^@]+$'
    return re.match(pattern, email) is not None

def register_user(email, password, name='', role='user'):
    """
    Регистрация нового пользователя.
    Проверяет уникальность email, валидность email, минимальную длину пароля.
    Пароль сразу хэшируется.
    """
    if not is_valid_email(email):
        return False, 'Неверный формат email.'
    if len(password) < 5:
        return False, 'Пароль слишком короткий (минимум 5 символов).'
    users = load_data('users.json')
    if any(u['email'].lower() == email.lower() for u in users):
        return False, 'Такой email уже зарегистрирован.'
    from .utils import generate_id
    new_user = {
        'id': generate_id(users),
        'email': email,
        'password': hash_password(password),
        'role': role,
        'name': name
    }
    users.append(new_user)
    save_data('users.json', users)
    log(f'Зарегистрирован новый пользователь: {email}, роль: {role}')
    return True, 'Пользователь успешно зарегистрирован.'
