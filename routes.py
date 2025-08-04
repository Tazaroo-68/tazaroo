# app/routes.py

from flask import Blueprint, render_template, redirect, url_for, request, session, flash, abort
from .auth import authenticate_user, login_required, register_user, hash_password
from .utils import load_data, save_data, generate_id, email_exists, find_by_key
from .test_engine import grade_test
from .forms import LoginForm

main = Blueprint('main', __name__)

@main.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if 'user' in session:
        return redirect(url_for('main.dashboard'))
    if form.validate_on_submit():
        email = form.email.data.strip()
        password = form.password.data.strip()
        user = authenticate_user(email, password)
        if user:
            session['user'] = user
            flash('Вход выполнен.', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Неверный email или пароль', 'danger')
    return render_template('login.html', form=form)

# Главная страница
@main.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))

# Регистрация пользователя (доступна всем, но можно ограничить только админам)
@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        name = request.form.get('name', '').strip()
        success, message = register_user(email, password, name, role='user')
        if success:
            flash('Регистрация прошла успешно, войдите!', 'success')
            return redirect(url_for('main.login'))
        else:
            flash(message, 'danger')
    return render_template('register.html')

# Выход
@main.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('main.login'))

# Кабинет пользователя
@main.route('/dashboard')
@login_required()
def dashboard():
    user = session['user']
    tests = load_data('tests.json')
    results = load_data('results.json')
    user_results = [r for r in results if r['user_id'] == user['id']]
    return render_template('dashboard.html', user=user, tests=tests, results=user_results)

# Панель администратора
@main.route('/admin')
@login_required(role='admin')
def admin_panel():
    users = load_data('users.json')
    tests = load_data('tests.json')
    results = load_data('results.json')
    return render_template('admin_panel.html', users=users, tests=tests, results=results, user=session['user'])

# Добавление пользователя (админ)
@main.route('/add_user', methods=['GET', 'POST'])
@login_required(role='admin')
def add_user():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', 'user').strip()
        name = request.form.get('name', '').strip()
        from .auth import register_user
        success, message = register_user(email, password, name, role)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('main.admin_panel'))
    return render_template('add_user.html')

# Удаление пользователя (админ)
@main.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required(role='admin')
def delete_user(user_id):
    users = load_data('users.json')
    users = [u for u in users if u['id'] != user_id]
    save_data('users.json', users)
    flash('Пользователь удалён.', 'warning')
    return redirect(url_for('main.admin_panel'))

# Добавление теста (админ)
@main.route('/add_test', methods=['GET', 'POST'])
@login_required(role='admin')
def add_test():
    if request.method == 'POST':
        tests = load_data('tests.json')
        title = request.form['title'].strip()
        questions = []
        for i in range(1, 6):  # 5 вопросов
            q = request.form.get(f'q{i}').strip()
            a = request.form.get(f'a{i}').strip()
            questions.append({'text': q, 'answer': a})
        new_test = {
            'id': generate_id(tests),
            'title': title,
            'questions': questions
        }
        tests.append(new_test)
        save_data('tests.json', tests)
        flash('Тест добавлен.', 'success')
        return redirect(url_for('main.admin_panel'))
    return render_template('add_test.html')

# Удаление теста (админ)
@main.route('/delete_test/<int:test_id>', methods=['POST'])
@login_required(role='admin')
def delete_test(test_id):
    tests = load_data('tests.json')
    tests = [t for t in tests if t['id'] != test_id]
    save_data('tests.json', tests)
    flash('Тест удалён.', 'warning')
    return redirect(url_for('main.admin_panel'))

# Просмотр результатов (админ)
@main.route('/results_all')
@login_required(role='admin')
def results_all():
    results = load_data('results.json')
    users = load_data('users.json')
    tests = load_data('tests.json')
    # Делаем словарь для быстрого поиска
    users_by_id = {u['id']: u for u in users}
    tests_by_id = {t['id']: t for t in tests}
    return render_template('results_all.html', results=results, users=users_by_id, tests=tests_by_id)

# Прохождение теста
@main.route('/test/<int:test_id>', methods=['GET', 'POST'])
@login_required()
def pass_test(test_id):
    user = session['user']
    tests = load_data('tests.json')
    test = next((t for t in tests if t['id'] == test_id), None)
    if not test:
        flash('Тест не найден.', 'danger')
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        answers = [request.form.get(f'answer{i+1}', '') for i in range(len(test['questions']))]
        score, percent = grade_test(test, answers)
        results = load_data('results.json')
        results.append({
            'user_id': user['id'],
            'test_id': test_id,
            'answers': answers,
            'score': score,
            'percent': percent
        })
        save_data('results.json', results)
        flash('Тест завершён. Результат сохранён.', 'success')
        return redirect(url_for('main.results', test_id=test_id))
    return render_template('test.html', test=test)

# Просмотр результата теста для пользователя
@main.route('/results/<int:test_id>')
@login_required()
def results(test_id):
    user = session['user']
    tests = load_data('tests.json')
    test = next((t for t in tests if t['id'] == test_id), None)
    results = load_data('results.json')
    user_results = [r for r in results if r['user_id'] == user['id'] and r['test_id'] == test_id]
    return render_template('results.html', test=test, user_results=user_results)

# --- Можно добавлять новые маршруты и расширения ---
