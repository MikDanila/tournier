## Обновление миграций после изменения моделей:

```
alembic revision --autogenerate
```

```
alembic upgrade head
```

## Откат миграции:

```
alembic downgrade 1bf268962499
```


## Запуск приложения:

```
streamlit run ui.py
```

```
uv run api.py
```
