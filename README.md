# kick-bot

## Установка зависимостей

```shell
python 3.12 -m venv venv
source venv/bin/activate
pip install poetry==1.8.4
poetry install
```

### Миграции

```shell
cd src
export POSTGRES_CONNECTION_STRING=postgresql://pguser:pgpass@localhost/rttf_bot
export DB_URL=postgresql://pguser:pgpass@localhost/rttf_bot
alembic upgrade head
```

1. Создание и заполнение файла `.env`

```shell
cp .env.example .env
```
