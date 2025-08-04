# app/__init__.py

from flask import Flask
from flask_wtf import CSRFProtect

# Можешь подключать другие расширения (например, flask-login, flask-mail, flask-migrate) вот так:
# from flask_login import LoginManager
# login_manager = LoginManager()

csrf = CSRFProtect()

def create_app():
    """
    Фабрика Flask-приложения.
    Здесь инициализируются:
      - глобальные настройки и секретные ключи
      - все расширения (CSRF, LoginManager, ... )
      - blueprints (routes, api, ... )
    """

    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    
    # Конфигурация из config.py
    app.config.from_pyfile('../config.py')

    # Гарантия наличия SECRET_KEY (для сессий и защиты форм)
    if not app.config.get("SECRET_KEY"):
        import secrets
        app.config["SECRET_KEY"] = secrets.token_hex(16)

    # --- Подключение расширений ---
    csrf.init_app(app)
    # login_manager.init_app(app) # если используешь flask-login

    # --- Регистрация Blueprint-ов ---
    from .routes import main as main_blueprint
    app.register_blueprint(main_blueprint)

    # Можно добавить api_blueprint, admin_blueprint и др.
    # from .api import api as api_blueprint
    # app.register_blueprint(api_blueprint, url_prefix='/api')

    # --- Глобальный обработчик ошибок ---
    @app.errorhandler(404)
    def not_found(e):
        return "<h1>404 — Страница не найдена</h1>", 404

    @app.errorhandler(500)
    def internal_error(e):
        return "<h1>500 — Внутренняя ошибка сервера</h1>", 500

    # --- Пример глобального before/after request ---
    # @app.before_request
    # def before_any_request():
    #     # можно сделать логирование или защиту

    # --- Пример shell context для flask shell ---
    @app.shell_context_processor
    def make_shell_context():
        return dict(app=app)

    return app
