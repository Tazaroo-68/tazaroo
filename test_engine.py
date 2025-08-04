# app/test_engine.py

def grade_test(test, answers):
    """
    Оценивает тест по списку ответов.
    Возвращает (score, percent, details)
    details — подробный разбор по каждому вопросу: верно/неверно, правильный ответ, пользовательский.
    """
    score = 0
    total = 0
    details = []
    # Проверяем каждый вопрос
    for idx, question in enumerate(test.get('questions', [])):
        user_ans = answers[idx] if idx < len(answers) else ""
        right_ans = question.get('answer', '')
        is_correct = compare_answers(user_ans, right_ans)
        points = int(question.get('weight', 1))  # поддержка веса (по умолчанию 1)
        score += points if is_correct else 0
        total += points
        details.append({
            'question': question.get('text', ''),
            'user_answer': user_ans,
            'correct_answer': right_ans,
            'is_correct': is_correct,
            'points': points
        })
    percent = round(score / total * 100, 2) if total else 0.0
    return score, percent, details

def compare_answers(user_answer, correct_answer):
    """
    Сравнивает ответ пользователя и правильный.
    - Игнорирует регистр и лишние пробелы.
    - Можно добавить поддержку частичного совпадения (см. ниже).
    """
    # Строгое сравнение, но без регистра и с trim()
    if user_answer is None or correct_answer is None:
        return False
    return user_answer.strip().lower() == correct_answer.strip().lower()

# Если потребуется частичное совпадение (например, для коротких свободных ответов):
def compare_partial(user_answer, correct_answer, min_ratio=0.8):
    """
    Сравнивает строки с учетом частичного совпадения.
    Использует SequenceMatcher (Levenshtein-like), min_ratio — от 0 до 1.
    """
    from difflib import SequenceMatcher
    user = user_answer.strip().lower() if user_answer else ''
    correct = correct_answer.strip().lower() if correct_answer else ''
    if not user or not correct:
        return False
    ratio = SequenceMatcher(None, user, correct).ratio()
    return ratio >= min_ratio

# Можно добавить поддержку множественных правильных ответов
def compare_multiple(user_answer, correct_answers):
    """
    Проверяет совпадение ответа с любым из списка правильных.
    """
    if not isinstance(correct_answers, list):
        correct_answers = [correct_answers]
    return any(compare_answers(user_answer, ans) for ans in correct_answers)

# Функция для расширенной аналитики ошибок пользователя
def analyze_errors(details):
    """
    Возвращает список ошибок пользователя по тесту (для отчетов, показа в результатах).
    """
    return [d for d in details if not d['is_correct']]

# Поддержка таймера и лимитов (если нужно будет)
def is_time_over(start_time, end_time, limit_seconds):
    """
    Проверяет, вышло ли время на тест.
    start_time, end_time — объекты datetime.
    limit_seconds — лимит в секундах.
    """
    if not start_time or not end_time:
        return False
    delta = (end_time - start_time).total_seconds()
    return delta > limit_seconds
