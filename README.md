# Task Manager

FastAPI приложение для управления задачами с поддержкой Redis и PostgreSQL.

## Осталось

Дописать тесты

## Главное

Посмотрев стек вакансии решил показать возможность работать с обеими БД и реализовал сценарии как для редиса так и для постгри, ничего хардкодить для их выбора не надо, это можно сделать через CLI, по умолчанию работа ведется с Redis.

### Стек и технические требования

Обязательные: FastAPI, pytest, ruff(линтер - чистый код)
Опциональные: Swagger, Docker, README.md
Дополнительные: PostgreSQL+SQLAlchemy+psycopg2, Redis, Pydantic, Typer, httpx

### TODO если проект будет выходить из MVP

Реализовать миграции, сервисный слой + инъекцию зависимостей в роутах, миддлвейр с логированием и безопасностью, кэширование запросов, CI/CD, мультисборка контейнера

## Установка

1. Клонируйте репозиторий:

```bash
git clone <repository-url>
cd test-task-manager
```

2. Создайте и активируйте виртуальное окружение:

```bash
# Создание виртуального окружения
python -m venv venv

# Или через UV(активация будет подсказанна в CLI)
uv venv

# Активация на Windows
venv\Scripts\activate

# Активация на Linux/Mac
source venv/bin/activate
```

3. Установите зависимости:

```bash
# С помощью pip
pip install -e .

# Или с помощью uv
uv pip install -e .
```

## Настройка

1. Создайте файл `.env` на основе примера:

```bash
cp env.example .env
```

2. Настройте подключения к базам данных в `.env`:

### Redis

```env
REDIS_DB_URL=redis://127.0.0.1:6379/0
```

### PostgreSQL

```env
POSTGRES_DB_NAME=db_tasks
POSTGRES_DB_URL=postgresql://postgres:admin@localhost:5432/db_tasks
ADMIN_POSTGRES_DB_URL=postgresql://postgres:admin@localhost:5432/postgres
```

## Запуск

### На своей локальной машине

**Важно:** Перед запуском убедитесь, что соответствующая база данных запущена.

```bash
# Запустите Redis сервер (если планируете запуск через редис)
redis-server

# Или через Docker
docker run -d -p 6379:6379 redis:7-alpine

# Запуск приложения(redis по умолчанию)
python main.py

# Запустите PostgreSQL сервер (если планируете запуск через постгрес)
# Или через Docker
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=admin -e POSTGRES_DB=db_tasks postgres:15-alpine

# С PostgreSQL
python main.py -d postgres

# С указанием хоста и порта
python main.py -d redis --host 0.0.0.0 --port 8080
```

### В Docker

Настраивать БД не нужно, это сделает docker-compose

```bash
# С Redis
docker-compose --profile redis up

# С PostgreSQL
docker-compose --profile postgres up
```

## API

После запуска сервер будет доступен по адресу `http://localhost:8000`

- API документация: `http://localhost:8000/docs`

### Эндпоинты

- `POST /tasks/` - Создание задачи, UUID можно указать или он сам установится
- `GET /tasks/` - Получение всех задач
- `GET /tasks/{task_id}` - Получение задачи по UUID
- `PATCH /tasks/{task_id}` - Обновление задачи
- `DELETE /tasks/{task_id}` - Удаление задачи

## Тестирование

```bash
# Все тесты
pytest

# Только unit тесты
pytest -m unit

# Только integration тесты
pytest -m integration
```

## Разработка

```bash
# Установка dev зависимостей
pip install -e ".[dev]"

# Линтинг кода
ruff check .
```
