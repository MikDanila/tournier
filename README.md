# Tournament Overlay Admin Panel

Proof of concept админки для управления турнирами с overlay для стримов. Позволяет управлять участниками, турнирной сеткой и выводить информацию в виде overlay для OBS/стримов.

## Стек

- **Backend:** FastAPI
- **Frontend:** Streamlit
- **База данных:** SQLite (aiosqlite)
- **Миграции:** Alembic

## Переменные окружения

Настройки в `app/config.py`:

| Переменная | Описание | Dev | Prod |
|------------|----------|-----|------|
| `HOSTNAME` | URL API (host:port) | `http://localhost:8000` | Реальный домен |
| `DATABASE_URL` | Строка подключения к БД | `sqlite+aiosqlite:///tournaments.db` | Требует заполнения |
| `UPLOADS_DIR` | Папка для загрузок | `uploads` | Требует заполнения |
| `FASTAPI_DEBUG` | Режим отладки | `True` | `False` |
| `FASTAPI_TITLE` | Название API | `Tournament Overlay API` | По желанию |
| `FASTAPI_PORT` | Порт API | `8000` | Не требует изменений |
| `FASTAPI_RELOAD` | Автоперезагрузка | `True` | `False` |
| `SQL_DEBUG` | Логи SQL запросов | `True` | `False` |

## Запуск

### Разработка

```bash
# Backend API
uv run api.py

# Frontend (Streamlit)
streamlit run ui.py
```

### Миграции

```bash
# Создать миграцию после изменения моделей
alembic revision --autogenerate

# Применить миграции
alembic upgrade head

# Откатить миграцию
alembic downgrade <revision>
```
