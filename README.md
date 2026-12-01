# VK ответы — ДЗ 4

## Локальный запуск

Нужны Python 3.12 (команда `python`) и запущенный PostgreSQL. Скопируйте `.env.example` в `.env.local`, задайте `DJANGO_SECRET_KEY` и укажите параметры созданной базы и её пользователя.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

## Основные маршруты

- `/`, `/hot/`, `/tag/<slug>/` — новые вопросы, популярные вопросы и вопросы по тегу.
- `/question/<id>/`, `/ask/` — просмотр вопроса с ответами и создание вопроса.
- `/login/`, `/signup/`, `/profile/` — вход, регистрация и настройки профиля.

## Docker

Скопируйте `.env.example` в `.env.docker`. В этом файле укажите `DB_HOST=db` и задайте `DJANGO_SECRET_KEY` и `POSTGRES_PASSWORD`.

Из корня проекта запустите Docker Compose.

```sh
docker compose --env-file .env.docker up -d --build --wait
```

Сайт откроется на [localhost:8000](http://localhost:8000/).

## Данные для ручной проверки

```sh
docker compose --env-file .env.docker exec web python manage.py fill_db 2
```
