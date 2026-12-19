# SideJob API

Асинхронный REST API для Mini App и общей базы SideJob. В каркасе есть конфигурация, подключение, модели и миграции. Роутер `/api/v1` пока пуст.

Python 3.12, FastAPI, Uvicorn, SQLAlchemy 2.0 Async, asyncpg, PostgreSQL 16, Alembic, Pydantic 2 и pydantic-settings. Для запуска используется Docker Compose, для тестирования — pytest и pytest-asyncio.

## Запуск в Docker

Нужны работающий PostgreSQL с сетевым именем `postgres` и внешняя сеть `side_job_network`. Compose запускает только сервис `api`. При первом запуске без локального .env скопируйте .env.example в .env и заполните параметры доступа. Пароль обязателен.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker network inspect side_job_network
docker compose up -d --build
docker compose logs -f api
```

По умолчанию доступны [Swagger UI](http://localhost:8000/docs), [ReDoc](http://localhost:8000/redoc) и [OpenAPI](http://localhost:8000/openapi.json). Если порт занят, задайте `$env:API_HOST_PORT = "8080"` перед запуском и открывайте документацию на порту 8080. Остановка — `docker compose down`.

## Настройки

Все параметры перечислены в [.env.example](.env.example). Переменные процесса имеют приоритет над .env. Конфигурация проверяется при старте.

- APP_NAME, APP_ENV, APP_DEBUG задают название, окружение и режим отладки. В рабочем окружении отключите отладку.
- APP_HOST и APP_PORT задают адрес и порт Uvicorn внутри контейнера. API_PREFIX задаёт префикс маршрутов.
- POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER и POSTGRES_PASSWORD задают подключение. URL собирается из отдельных значений. Не коммитьте .env.
- DB_POOL_SIZE, DB_MAX_OVERFLOW и DB_POOL_TIMEOUT задают размер пула, дополнительные соединения и ожидание в секундах. DB_ECHO включает вывод SQL со скрытыми параметрами. Оставляйте его выключенным вне разработки.
- LOG_LEVEL задаёт уровень от DEBUG до CRITICAL. LOG_DIR по умолчанию указывает на logs. Процессу с UID 10001 нужна запись в примонтированную папку. Сообщения приложения идут в stdout и api.log с ротацией по 5 МиБ и пятью архивами.

При старте выполняется SELECT 1. При недоступности БД запуск прерывается. При остановке освобождается пул. Зависимость SessionDep закрывает сессию и откатывает транзакцию при ошибке. Успешную транзакцию фиксирует вызывающий код. Для связей с lazy="raise" используйте явную загрузку, например selectinload.

## Локальный запуск в PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m app.main
```

Для запуска вне Docker укажите доступный с хоста адрес и порт PostgreSQL в переменных процесса. Имя postgres разрешается внутри сети Docker. У проверенного контейнера SideJob порт на хост не опубликован. Для работы с ним используйте Compose.

## Структура

- app/main.py — FastAPI и жизненный цикл приложения.
- app/api — зависимости и версионированный роутер.
- app/core — настройки, логирование и исключения.
- app/db — движок, сессии, модели, перечисления и тип POINT.
- app/repositories, app/services, app/schemas, app/utils — пакеты для будущего доступа к данным, бизнес-логики, схем и вспомогательных функций.
- alembic/versions — миграции. logs — локальные журналы. tests — проверки каркаса и БД.

## Сверка Sidejob.canvas и PostgreSQL

В API 21 модель. Из них 20 описаны в Canvas. Существующая таблица telegram_contacts сохранена отдельно. Для записи сообщения достаточно положительного sender_id. Ссылки на telegram_contacts нет. Для событий оставлены recorded_at, индекс истории, защита от повторного удаления и ограничение на ID ответа из действующей БД.

Чаты и топики хранятся в telegram_sources. PostgreSQL вычисляет topic_key из topic_id, подставляя 0 для чата. Сообщение ссылается на источник по паре (chat_id, topic_key). Для записи задавайте chat_id и topic_id. Связь source доступна для чтения. Темы источников, резюме и вакансий ссылаются на общий справочник themes по имени.

## Миграции

Ревизия `0000_topics` описывает пять существующих таблиц Userbot. Ревизия `0001_themes` создаёт 15 таблиц Parser и API. Ревизия `0002_parser` добавляет версии сообщений и время повтора в очередь OpenRouter, а также создаёт единственную строку `openrouter_rate_limit`. Запуск приложения не меняет схему.

Для перехода с `0001_themes` выполните `docker compose build api`, затем `docker compose run --rm --no-deps api alembic upgrade head`. Повторный stamp не требуется. Все старые запросы получают NULL в event_id. При нескольких запросах на одну пару (chat_id, message_id) миграция прервётся без удаления данных. Найти такие группы до обновления можно запросом

```sql
SELECT chat_id, message_id, count(*)
FROM openrouter_requests
GROUP BY chat_id, message_id
HAVING count(*) > 1;
```

Откат до `0001_themes` сохраняет строки очереди, но удаляет event_id, next_attempt_at и состояние лимитов. После отката разные версии могут помешать повторному обновлению.

На пустой базе выполните `docker compose run --rm api alembic upgrade head`. Для просмотра SQL используйте флаг `--sql`.

Для существующей базы без истории Alembic сначала сравните схему с `0000_topics`. Проверьте составной ключ источника, вычисляемые столбцы, внешние ключи, ограничения, индексы и ENUM. Команда stamp только отмечает ревизию. Она не проверяет структуру. Если ранее применялись черновые версии 0000 или 0001 с telegram_topics или professions, эта последовательность не подходит. Для них требуется отдельный перенос данных.

После сверки на копии базы с пятью таблицами Userbot выполните следующие команды.

```powershell
docker compose run --rm api alembic stamp 0000_topics
docker compose run --rm api alembic upgrade head
docker compose run --rm api alembic check
```

Просмотреть только добавляемые объекты можно через `docker compose run --rm api alembic upgrade 0000_topics:head --sql`. Для общей рабочей базы предварительно согласуйте применение. Откат до 0000_topics удаляет 16 прикладных таблиц с данными. Откат до base удаляет и таблицы Userbot, даже если исходная версия была отмечена через stamp.

Для новой ревизии обновите тестовую базу до head, измените модели и пересоберите образ. Смонтируйте каталог миграций, чтобы сохранить файл на хосте.

```powershell
docker compose build api
docker compose run --rm -v "${PWD}/alembic:/srv/alembic" api alembic revision --autogenerate -m "describe change"
```

Проверьте обе функции ревизии и пересоберите образ перед применением. Alembic сравнивает типы, но изменения значений ENUM, CHECK и переименования проверяйте вручную. Не удаляйте общие типы. Для локального запуска используйте те же команды alembic без префикса Docker.

## Тесты

`python -m pytest -q` запускает проверки без подключения к БД. В контейнере используйте `docker compose run --rm api python -m pytest -q -p no:cacheprovider`.

Для интеграционных тестов передайте параметры подключения через переменные процесса и задайте TEST_POSTGRES_DB с именем отдельной тестовой базы после upgrade head. Тесты проверяют POINT, владельца фотографии и ссылки сообщений на чаты и топики, версии запросов OpenRouter и ограничения общей строки лимитов. Транзакции откатываются. Без TEST_POSTGRES_DB эти тесты пропускаются.
