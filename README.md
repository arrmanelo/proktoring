# 🚀 Testing System with Proctoring

Система онлайн-тестирования с прокторингом для образовательных учреждений.

## 📋 Стек технологий

### Backend
- **FastAPI** - современный асинхронный веб-фреймворк
- **PostgreSQL** - реляционная база данных
- **SQLAlchemy 2.0** - ORM с async support
- **JWT** - аутентификация
- **MinIO** - объектное хранилище (S3-compatible)

### Frontend (TODO - День 3-4)
- **React 18+** с Vite
- **React Router** - маршрутизация
- **i18next** - интернационализация (RU/KZ/EN)
- **TailwindCSS** - стилизация
- **Axios** - HTTP клиент

## 🏗️ Структура проекта

```
testing-system/
├── routes/              # API роутеры
│   ├── auth.py         # Аутентификация ✅
│   ├── tests.py        # CRUD тестов ✅
│   ├── questions.py    # CRUD вопросов ✅
│   ├── sessions.py     # Сессии тестирования (TODO)
│   ├── proctoring.py   # Прокторинг (TODO)
│   └── results.py      # Результаты (TODO)
├── models.py           # SQLAlchemy модели ✅
├── schemas.py          # Pydantic схемы ✅
├── database.py         # Подключение к БД ✅
├── config.py           # Настройки ✅
├── security.py         # JWT и безопасность ✅
├── main.py            # Точка входа FastAPI ✅
├── requirements.txt   # Python зависимости ✅
├── Dockerfile         # Docker образ ✅
└── docker-compose.yml # Оркестрация контейнеров ✅
```

## 🚀 Быстрый старт

### 1. Создать .env файл
```bash
cp .env.example .env
```

### 2. Запустить через Docker Compose
```bash
docker-compose up --build
```

### 3. Проверить работу
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (minioadmin / minioadmin)

## 🔑 API Эндпоинты (ГОТОВО)

### Аутентификация ✅
- `POST /api/auth/register` - регистрация
- `POST /api/auth/login` - вход
- `GET /api/auth/me` - текущий пользователь

### Тесты ✅
- `GET /api/tests` - список тестов
- `POST /api/tests` - создать тест (admin)
- `GET /api/tests/{id}` - детали теста
- `PUT /api/tests/{id}` - обновить (admin)
- `DELETE /api/tests/{id}` - удалить (admin)

### Вопросы ✅
- `POST /api/questions` - создать вопрос (admin)
- `GET /api/questions?test_id={id}` - вопросы теста
- `PUT /api/questions/{id}` - обновить (admin)
- `DELETE /api/questions/{id}` - удалить (admin)

## 📅 ROADMAP (7 дней)

### ✅ День 1: ГОТОВО!
- [x] Схема БД + ER-диаграмма
- [x] SQLAlchemy модели (8 таблиц)
- [x] FastAPI структура
- [x] Аутентификация JWT
- [x] CRUD тестов
- [x] CRUD вопросов
- [x] Docker Compose

### 🔄 СЛЕДУЮЩИЕ ШАГИ:
- **День 2**: Sessions API (старт/завершение теста, ответы)
- **День 3-4**: React фронтенд
- **День 5**: Прокторинг (камера)
- **День 6**: Результаты + автопроверка
- **День 7**: Полировка + деплой

## 🎯 ПРОМПТЫ ДЛЯ ПРОДОЛЖЕНИЯ

### ПРОМПТ 1: "День 2 - Sessions API"
```
Создай routes/sessions.py для FastAPI с эндпоинтами:
1. POST /api/sessions - начать тест (создать test_session)
2. POST /api/sessions/{id}/answer - сохранить ответ студента
3. POST /api/sessions/{id}/complete - завершить тест
4. GET /api/sessions/{id} - получить детали сессии
С валидацией, проверкой прав, автопроверкой MCQ.
```

### ПРОМПТ 2: "React Setup"
```
Создай React проект (Vite) с:
- React Router (Login, Tests, CreateTest, TakeTest)
- i18next (ru/kz/en)
- Axios с interceptors для JWT
- TailwindCSS
- Auth context
```

Полный список промптов в начале разговора! 👆

## 📝 Важно

- Все файлы созданы и готовы к использованию
- База данных инициализируется автоматически при старте
- Swagger документация доступна на /docs
- Текущий статус: Backend CRUD готов, можно тестировать
