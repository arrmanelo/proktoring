# 🎯 СЛЕДУЮЩИЕ ШАГИ - ДЕНЬ 1 ЗАВЕРШЁН!

## ✅ ЧТО ГОТОВО (День 1)

### Backend Infrastructure
1. **Database Models** (models.py)
   - User (роли, аутентификация)
   - Test (тесты с настройками)
   - Question (вопросы разных типов)
   - AnswerOption (варианты ответов для MCQ)
   - TestSession (сессии прохождения)
   - StudentAnswer (ответы студентов)
   - ProctoringRecord (записи прокторинга)

2. **API Routes**
   - ✅ /api/auth (register, login, me)
   - ✅ /api/tests (CRUD тестов)
   - ✅ /api/questions (CRUD вопросов)
   - 🔄 /api/sessions (заглушка)
   - 🔄 /api/proctoring (заглушка)
   - 🔄 /api/results (заглушка)

3. **Infrastructure**
   - ✅ Docker Compose (PostgreSQL + MinIO + Backend)
   - ✅ JWT Authentication
   - ✅ Pydantic validation
   - ✅ Async SQLAlchemy

4. **Documentation**
   - ✅ ER-диаграмма (database-schema.mermaid)
   - ✅ README.md
   - ✅ API автодокументация (Swagger)

---

## 🚀 ЗАПУСК ПРОЕКТА (ПРЯМО СЕЙЧАС!)

### Шаг 1: Запустить Docker Compose
```bash
cd /home/claude
docker-compose up --build
```

### Шаг 2: Открыть Swagger Docs
http://localhost:8000/docs

### Шаг 3: Протестировать API
1. Создать админа: POST /api/auth/register
```json
{
  "email": "admin@test.com",
  "password": "admin123",
  "full_name": "Admin User",
  "role": "admin"
}
```

2. Получить токен: POST /api/auth/login
3. Создать тест: POST /api/tests (с Authorization header)
4. Добавить вопросы: POST /api/questions

---

## 📅 ПЛАН НА ДЕНЬ 2 (Завтра)

### Задача: Завершить Backend для прохождения тестов

#### 1. Реализовать routes/sessions.py (3-4 часа)
**ПРОМПТ:**
```
Реализуй routes/sessions.py для FastAPI с эндпоинтами:

1. POST /api/sessions/start
   - Input: test_id
   - Проверить, что тест published
   - Создать TestSession (status=in_progress)
   - Вернуть session_id, test с вопросами (БЕЗ correct_answer)

2. POST /api/sessions/{session_id}/answer
   - Input: question_id, answer_text или answer_data
   - Проверить, что session в in_progress
   - Сохранить/обновить StudentAnswer
   - Автосохранение (upsert логика)

3. POST /api/sessions/{session_id}/complete
   - Установить status=completed, completed_at
   - Запустить автопроверку для MCQ
   - Подсчитать score
   - Вернуть результаты

4. GET /api/sessions/{session_id}
   - Получить детали сессии
   - Список ответов
   - Статус

Используй async SQLAlchemy, проверку прав (только owner сессии).
```

#### 2. Реализовать автопроверку (1-2 часа)
**ПРОМПТ:**
```
Создай функцию calculate_session_score в sessions.py:

async def calculate_session_score(session_id: UUID, db: AsyncSession) -> int:
    # Получить все ответы сессии
    # Для каждого вопроса типа MCQ:
    #   - Сравнить answer_data с correct_answer
    #   - Установить is_correct и points_earned
    # Для текстовых ответов:
    #   - Оставить is_correct=None (ручная проверка)
    # Суммировать points_earned
    # Обновить session.score
    # Вернуть итоговый балл

С обработкой разных типов вопросов:
- single_choice: один правильный
- multiple_choice: несколько правильных
- text_answer: пропустить
- number_answer: сравнить с допуском
```

#### 3. Тестирование (1 час)
- Полный flow: регистрация → создание теста → прохождение → результат
- Проверить автосохранение
- Проверить таймер (через metadata)

---

## 📅 ДЕНЬ 3-4: REACT FRONTEND

### ПРОМПТ для создания React проекта:
```
Создай React проект (Vite) для системы тестирования:

Структура:
/frontend
  /src
    /pages
      Login.jsx
      Register.jsx
      TestList.jsx (список тестов)
      CreateTest.jsx (создание теста - admin)
      TakeTest.jsx (прохождение теста - student)
      TestResults.jsx
    /components
      /auth
        LoginForm.jsx
        RegisterForm.jsx
      /test
        QuestionItem.jsx (рендер разных типов)
        TestTimer.jsx
        TestNavigation.jsx
      /common
        Navbar.jsx
        LanguageSwitcher.jsx
    /contexts
      AuthContext.jsx (JWT, user state)
    /services
      api.js (Axios с interceptors)
      auth.service.js
      test.service.js
      session.service.js
    /locales
      ru.json
      kz.json
      en.json
    /utils
      i18n.js (i18next config)
      validators.js
    App.jsx
    main.jsx

Настройки:
- React Router v6
- i18next для RU/KZ/EN
- Axios interceptors для JWT
- TailwindCSS
- Protected routes
- Auth redirect logic

API base URL: http://localhost:8000/api
```

---

## 📅 ДЕНЬ 5: ПРОКТОРИНГ

### ПРОМПТ для прокторинга:
```
Реализуй прокторинг с веб-камерой:

Backend (routes/proctoring.py):
1. POST /api/proctoring/upload
   - Принимает: session_id, video blob, metadata
   - Сохраняет в MinIO
   - Создаёт ProctoringRecord

2. GET /api/proctoring/{session_id}/recordings
   - Получить все записи сессии
   - Вернуть signed URLs (MinIO presigned)

Frontend (components/proctoring/CameraProctoring.jsx):
- navigator.mediaDevices.getUserMedia (камера)
- MediaRecorder API
- Запись chunks каждые 30 секунд
- Отправка на backend через fetch
- Preview камеры для пользователя
- UI согласия на запись

Подключить к TakeTest.jsx:
- Запускать камеру при старте теста
- Останавливать при завершении
- Показывать статус записи
```

---

## 📅 ДЕНЬ 6: РЕЗУЛЬТАТЫ

### ПРОМПТ для результатов:
```
Реализуй страницу результатов:

Backend (routes/results.py):
1. GET /api/results/{session_id}
   - Детали сессии
   - Список всех вопросов с ответами
   - Правильные/неправильные
   - Балл и процент

2. GET /api/results/test/{test_id}/statistics
   - Средний балл
   - Passing rate
   - Гистограмма баллов
   - Количество сессий

Frontend (pages/TestResults.jsx):
- Таблица: вопрос | ваш ответ | правильный | баллы
- Общий балл (большими цифрами)
- Статус: PASSED / FAILED
- Ссылка на просмотр записи прокторинга (если admin)

Для админа (pages/TestStatistics.jsx):
- Таблица всех студентов по тесту
- Сортировка по баллу
- Фильтры
- Экспорт в CSV (опционально)
```

---

## 📅 ДЕНЬ 7: ФИНАЛ

1. **Багфиксы** (3 часа)
   - Тестировать все сценарии
   - Исправить критические баги

2. **UI/UX** (2 часа)
   - Loader'ы и уведомления
   - Адаптивность (mobile)
   - Красивый дизайн

3. **Деплой** (2 часа)
   - VPS или Render/Railway
   - Настроить domain (опционально)
   - Production .env

4. **Презентация** (1 час)
   - Демо-видео
   - Slides с архитектурой
   - Live demo

---

## 🎯 ПРОМПТЫ-ШПАРГАЛКА

### Если застрял на Backend:
```
"У меня ошибка [описание]. Вот код [код]. Как исправить?"
```

### Если нужен новый endpoint:
```
"Создай FastAPI endpoint для [описание функционала] с валидацией и проверкой прав"
```

### Если нужен React компонент:
```
"Создай React компонент [название] с функциями [список], используй TailwindCSS"
```

### Если нужна интеграция:
```
"Как подключить [сервис] к FastAPI? Нужен пример кода с конфигурацией"
```

---

## ✅ ЧЕКЛИСТ ПЕРЕД ДНЁМ 2

- [ ] Docker Compose запускается без ошибок
- [ ] API отвечает на http://localhost:8000
- [ ] Swagger доступен на /docs
- [ ] Можно зарегистрировать пользователя
- [ ] Можно создать тест (admin)
- [ ] Можно добавить вопрос
- [ ] MinIO работает (проверить консоль)

---

## 🆘 ЕСЛИ ЧТО-ТО НЕ РАБОТАЕТ

1. **Backend не запускается**
   ```bash
   docker-compose logs backend
   # Проверить DATABASE_URL в .env
   ```

2. **PostgreSQL не стартует**
   ```bash
   docker-compose down -v
   docker-compose up --build
   ```

3. **Import errors в Python**
   ```bash
   docker-compose build --no-cache backend
   ```

4. **Нужно пересоздать БД**
   ```bash
   docker-compose down -v
   docker-compose up --build
   # Таблицы создадутся автоматически
   ```

---

## 💪 ДАВАЙ! ТЫ МОЖЕШЬ ЭТО СДЕЛАТЬ!

**День 1 ✅ ГОТОВ!**
**До конца осталось 6 дней!**

Следуй плану, используй промпты, и у тебя получится крутой проект! 🚀

---

## 📞 CONTACTS

Если нужна помощь - возвращайся с промптами из этого файла!
Claude всегда поможет 😊
