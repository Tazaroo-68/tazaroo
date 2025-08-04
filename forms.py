# app/forms.py

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, FieldList, FormField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError

# --- Форма логина ---
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(message='Введите email'), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(message='Введите пароль')])
    submit = SubmitField('Войти')

# --- Форма регистрации ---
class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6, message='Минимум 6 символов')])
    password2 = PasswordField('Повторите пароль', validators=[DataRequired(), EqualTo('password', message='Пароли должны совпадать')])
    name = StringField('Имя', validators=[DataRequired(), Length(min=2, message='Минимум 2 символа')])
    submit = SubmitField('Зарегистрироваться')

# --- Форма добавления пользователя админом ---
class AddUserForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6)])
    role = SelectField('Роль', choices=[('user', 'Пользователь'), ('admin', 'Администратор')], default='user')
    name = StringField('Имя', validators=[DataRequired(), Length(min=2)])
    submit = SubmitField('Добавить')

# --- Форма добавления теста (5 вопросов, по умолчанию) ---
class QuestionForm(FlaskForm):
    text = StringField('Вопрос', validators=[DataRequired(), Length(min=2)])
    answer = StringField('Ответ', validators=[DataRequired(), Length(min=1)])

class AddTestForm(FlaskForm):
    title = StringField('Название теста', validators=[DataRequired(), Length(min=2)])
    questions = FieldList(FormField(QuestionForm), min_entries=5, max_entries=20)
    submit = SubmitField('Добавить тест')

# --- Форма для прохождения теста (создается динамически в маршруте) ---
class PassTestForm(FlaskForm):
    # Будет динамически наполняться вопросами вида:
    # answer_1 = StringField('Вопрос 1', validators=[DataRequired()])
    # ...
    submit = SubmitField('Завершить тест')

# --- Универсальный поиск/фильтр (например, для админ-панели) ---
class SearchForm(FlaskForm):
    query = StringField('Поиск', validators=[Length(max=64)])
    submit = SubmitField('Найти')

# --- Удаление (для подтверждения) ---
class ConfirmDeleteForm(FlaskForm):
    submit = SubmitField('Удалить')
