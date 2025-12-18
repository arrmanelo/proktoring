# 🧪 Руководство по тестированию API

## Запуск проекта

### С Docker (рекомендуется)
```bash
cd /home/user/proktoring/testing-system-backend
docker-compose up --build
```

### Без Docker (требует PostgreSQL)
```bash
# 1. Установить PostgreSQL
# 2. Создать базу данных testing_system
# 3. Создать .env файл:
cat > .env << EOF
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/testing_system
SECRET_KEY=dev-secret-key-change-in-production
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
EOF

# 4. Установить зависимости
pip install -r requirements.txt

# 5. Запустить сервер
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### Swagger UI
После запуска открыть: http://localhost:8000/docs

---

## 📋 Полный сценарий тестирования (День 2)

### Шаг 1: Регистрация администратора
**POST** `/api/auth/register`

```json
{
  "email": "admin@test.com",
  "password": "admin123456",
  "full_name": "Admin User",
  "role": "admin"
}
```

**Ожидаемый результат:**
- Статус 201
- Получить `access_token`

---

### Шаг 2: Регистрация студента
**POST** `/api/auth/register`

```json
{
  "email": "student@test.com",
  "password": "student123",
  "full_name": "John Student",
  "role": "student"
}
```

**Ожидаемый результат:**
- Статус 201
- Получить `access_token`

---

### Шаг 3: Создание теста (как админ)
**POST** `/api/tests`
**Authorization:** `Bearer <admin_access_token>`

```json
{
  "title": "Python Basics Test",
  "description": "Тест на знание основ Python",
  "duration_minutes": 30,
  "passing_score": 70
}
```

**Ожидаемый результат:**
- Статус 201
- Получить `test_id`

---

### Шаг 4: Добавление вопросов (как админ)

#### Вопрос 1: Single Choice
**POST** `/api/questions`
**Authorization:** `Bearer <admin_access_token>`

```json
{
  "test_id": "<test_id>",
  "question_text": "Что выведет print(2 + 2)?",
  "question_type": "single_choice",
  "points": 5,
  "order_index": 1,
  "answer_options": [
    {
      "option_text": "3",
      "is_correct": false,
      "order_index": 1
    },
    {
      "option_text": "4",
      "is_correct": true,
      "order_index": 2
    },
    {
      "option_text": "22",
      "is_correct": false,
      "order_index": 3
    }
  ]
}
```

#### Вопрос 2: Multiple Choice
**POST** `/api/questions`
**Authorization:** `Bearer <admin_access_token>`

```json
{
  "test_id": "<test_id>",
  "question_text": "Какие из этих типов данных неизменяемы в Python?",
  "question_type": "multiple_choice",
  "points": 10,
  "order_index": 2,
  "answer_options": [
    {
      "option_text": "list",
      "is_correct": false,
      "order_index": 1
    },
    {
      "option_text": "tuple",
      "is_correct": true,
      "order_index": 2
    },
    {
      "option_text": "str",
      "is_correct": true,
      "order_index": 3
    },
    {
      "option_text": "dict",
      "is_correct": false,
      "order_index": 4
    }
  ]
}
```

#### Вопрос 3: Number Answer
**POST** `/api/questions`
**Authorization:** `Bearer <admin_access_token>`

```json
{
  "test_id": "<test_id>",
  "question_text": "Сколько будет 10 * 5?",
  "question_type": "number_answer",
  "points": 5,
  "order_index": 3,
  "correct_answer": {
    "value": 50,
    "tolerance": 0
  }
}
```

#### Вопрос 4: Text Answer
**POST** `/api/questions`
**Authorization:** `Bearer <admin_access_token>`

```json
{
  "test_id": "<test_id>",
  "question_text": "Что такое PEP 8?",
  "question_type": "text_answer",
  "points": 10,
  "order_index": 4,
  "correct_answer": null
}
```

---

### Шаг 5: Опубликовать тест (как админ)
**PATCH** `/api/tests/<test_id>`
**Authorization:** `Bearer <admin_access_token>`

```json
{
  "is_published": true
}
```

---

### Шаг 6: Начать тестовую сессию (как студент)
**POST** `/api/sessions/start`
**Authorization:** `Bearer <student_access_token>`

```json
{
  "test_id": "<test_id>"
}
```

**Ожидаемый результат:**
- Статус 201
- Получить `session_id`
- `status`: "in_progress"

---

### Шаг 7: Получить тест для прохождения
**GET** `/api/sessions/<session_id>/test`
**Authorization:** `Bearer <student_access_token>`

**Ожидаемый результат:**
- Список вопросов БЕЗ правильных ответов
- Опции для MCQ БЕЗ флага `is_correct`

---

### Шаг 8: Ответить на вопросы

#### Ответ на Single Choice (вопрос 1)
**POST** `/api/sessions/<session_id>/answer`
**Authorization:** `Bearer <student_access_token>`

```json
{
  "question_id": "<question_1_id>",
  "answer_data": {
    "selected_option_ids": ["<correct_option_id>"]
  }
}
```

#### Ответ на Multiple Choice (вопрос 2)
**POST** `/api/sessions/<session_id>/answer`
**Authorization:** `Bearer <student_access_token>`

```json
{
  "question_id": "<question_2_id>",
  "answer_data": {
    "selected_option_ids": ["<tuple_option_id>", "<str_option_id>"]
  }
}
```

#### Ответ на Number Answer (вопрос 3)
**POST** `/api/sessions/<session_id>/answer`
**Authorization:** `Bearer <student_access_token>`

```json
{
  "question_id": "<question_3_id>",
  "answer_text": "50"
}
```

#### Ответ на Text Answer (вопрос 4)
**POST** `/api/sessions/<session_id>/answer`
**Authorization:** `Bearer <student_access_token>`

```json
{
  "question_id": "<question_4_id>",
  "answer_text": "PEP 8 - это руководство по стилю кода Python"
}
```

**Проверка Auto-Save:**
- Изменить ответ на вопрос 1 (отправить другой вариант)
- Убедиться, что ответ обновляется, а не дублируется

---

### Шаг 9: Проверить сохраненные ответы
**GET** `/api/sessions/<session_id>/answers`
**Authorization:** `Bearer <student_access_token>`

**Ожидаемый результат:**
- Список всех ответов студента
- `is_correct` и `points_earned` = null (еще не проверено)

---

### Шаг 10: Завершить тест
**POST** `/api/sessions/<session_id>/complete`
**Authorization:** `Bearer <student_access_token>`

**Ожидаемый результат:**
- `status`: "completed"
- `completed_at`: timestamp
- `score`: автоматически рассчитанный балл
- Для Single/Multiple/Number вопросов: автопроверка
- Для Text вопросов: `is_correct` = null (ручная проверка)

**Ожидаемый балл (если все правильно):**
- Вопрос 1 (Single): 5 баллов
- Вопрос 2 (Multiple): 10 баллов
- Вопрос 3 (Number): 5 баллов
- Вопрос 4 (Text): не учитывается (null)
- **Итого: 20 баллов**

---

### Шаг 11: Проверить детали сессии
**GET** `/api/sessions/<session_id>`
**Authorization:** `Bearer <student_access_token>`

**Ожидаемый результат:**
- Полная информация о сессии
- Финальный балл
- Статус "completed"

---

### Шаг 12: Проверить ответы после завершения
**GET** `/api/sessions/<session_id>/answers`
**Authorization:** `Bearer <student_access_token>`

**Ожидаемый результат:**
- Для MCQ и Number: `is_correct` = true/false, `points_earned` = число
- Для Text: `is_correct` = null, `points_earned` = null

---

## ✅ Критерии успешного тестирования

### 1. Проверка прав доступа
- [ ] Студент НЕ может создать тест
- [ ] Студент видит только свои сессии
- [ ] Админ может создавать и публиковать тесты

### 2. Проверка бизнес-логики
- [ ] Нельзя начать тест, который не опубликован
- [ ] Нельзя отвечать на завершенную сессию
- [ ] Auto-save работает (повторный ответ обновляет, не дублирует)
- [ ] Студенты НЕ видят правильные ответы до завершения

### 3. Автопроверка
- [ ] Single Choice: правильный ответ = полные баллы
- [ ] Multiple Choice: все правильные + нет неправильных = баллы
- [ ] Number Answer: с учетом tolerance
- [ ] Text Answer: остается null (ручная проверка)

### 4. Endpoints работают
- [ ] POST /api/sessions/start
- [ ] GET /api/sessions/{id}/test
- [ ] POST /api/sessions/{id}/answer
- [ ] POST /api/sessions/{id}/complete
- [ ] GET /api/sessions/{id}
- [ ] GET /api/sessions/{id}/answers

---

## 🐛 Возможные ошибки

### "Test not found"
- Убедитесь, что `test_id` правильный
- Проверьте, что тест создан

### "Test is not published yet"
- Обновите тест: `PATCH /api/tests/{id}` с `{"is_published": true}`

### "You don't have access to this session"
- Используете токен другого пользователя
- Session принадлежит другому студенту

### "Cannot save answer: session is completed"
- Сессия уже завершена
- Создайте новую сессию

---

## 📊 Тестовые данные

### Успешный студент
- Email: student@test.com
- Password: student123
- Все ответы правильные → 20 баллов

### Студент с ошибками
- Email: student2@test.com
- Password: student123
- 1 ошибка в Multiple Choice → 10 баллов

---

## 🔍 Дополнительные проверки

### Swagger UI
1. Открыть http://localhost:8000/docs
2. Проверить, что все endpoints видны
3. Попробовать "Try it out"

### Database проверка (опционально)
```bash
docker exec -it testing_postgres psql -U postgres -d testing_system

# Проверить созданные записи
SELECT * FROM test_sessions;
SELECT * FROM student_answers;
SELECT * FROM questions;
```

---

## ✅ День 2 завершен, если:
- [x] ✅ Все 6 endpoints работают
- [x] ✅ Автопроверка корректна для всех типов вопросов
- [x] ✅ Auto-save работает
- [x] ✅ Правильные ответы скрыты от студентов
- [x] ✅ Балл рассчитывается автоматически
- [x] ✅ Проверка прав работает

**Следующий шаг: День 3-4 - React Frontend** 🚀
