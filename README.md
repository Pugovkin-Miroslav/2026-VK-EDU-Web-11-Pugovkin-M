# VK ответы — ДЗ 5

## Локальный запуск

Нужны Python 3.12 (команда `python`), PostgreSQL и Redis. Скопируйте `.env.example` в `.env.local`, задайте `DJANGO_SECRET_KEY` и укажите параметры созданной базы и её пользователя.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

## Docker

Скопируйте `.env.example` в `.env.docker`. В этом файле укажите `DB_HOST=db`, `REDIS_HOST=redis` и задайте `DJANGO_SECRET_KEY` и `POSTGRES_PASSWORD`.

Для Centrifugo задайте два разных случайных значения в `CENTRIFUGO_API_KEY` и `CENTRIFUGO_TOKEN_SECRET` в файле окружения выбранного режима запуска. Каждое можно получить командой `python -c "import secrets; print(secrets.token_hex(32))"`. В Docker worker публикует события через внутренний HTTP API, а клиент подключается через nginx по пути `/connection/websocket`.

Из корня проекта запустите Docker Compose.

```sh
docker compose --env-file .env.docker up -d --build --wait
```

Сайт откроется на [localhost:8000](http://localhost:8000/).

Письма о новых ответах можно посмотреть в [MailDev](http://localhost:1080/). За адрес сайта в письме отвечает `SITE_URL`.

## Проверка отдельного WSGI-приложения

После запуска Docker Compose приложение доступно на [localhost:8081](http://localhost:8081/).
Отправьте параметры в строке запроса и в теле POST-формы одним запросом.

```powershell
curl.exe --data "name=Ivan&empty=" "http://localhost:8081/?tag=web&tag=nginx"
```

В блоке `GET` появятся `tag=web` и `tag=nginx`, в блоке `POST` — `name=Ivan` и `empty=`.

## Данные для ручной проверки

```sh
docker compose --env-file .env.docker exec web python manage.py fill_db 2
```
