# SQL и RAG: учебная лаборатория

Практический курс для Joseph Shainsky: от SQL по небольшой CRM до RAG и text-to-SQL.
Теория на русском. Код, имена файлов и комментарии на английском.

Вы не читаете учебник. В каждом уроке есть `starter.py` с функциями, которые нужно дописать, тесты и эталон в `solutions/`. Эталон не импортируется, пока вы сами не попросите.

## Цели

- Писать `SELECT`, `JOIN`, `GROUP BY`, индексы и читать `EXPLAIN`.
- Ходить в Postgres из Python: параметры, транзакции, миграции.
- Резать заметки на чанки, класть векторы в pgvector и искать ближайшие.
- Собрать гибридный поиск (полнотекст + вектор) и ответ с цитатами.
- Померить hit-rate и MRR на двух стратегиях нарезки.
- Не дать text-to-SQL выполнить запись или запрос к чужой таблице.

Если сравнивать с TypeScript: здесь нет Prisma Client. Запрос виден целиком, как `prisma.$queryRaw`, только параметры обязательны.

## Подготовка

Нужны [uv](https://docs.astral.sh/uv/) и Docker. Ключ OpenAI в файлы не кладём: уроки 4–6 вживую читают `OPENAI_API_KEY` из окружения. Тесты ключ не используют.

```bash
uv sync
docker compose up -d --wait
uv run pytest
```

Третья команда запускает **заготовки**. Они падают с `NotImplementedError` и текстом `TODO(...)`. Так и задумано: сообщение называет функцию, которую ещё не написали.

Локальный Postgres: пользователь `sqlrag`, пароль `sqlrag`, база `sql_rag_lab`, порт `5432`. Это учебный пароль контейнера, не секрет. Своя строка подключения: переменная `DATABASE_URL`. Тесты сами создают базу `sql_rag_lab_test` (или берут `TEST_DATABASE_URL`) и схему `lab`. Каждый тест откатывает транзакцию.

Модель для живых вызовов: `OPENAI_MODEL`. Если не задана, код берёт `gpt-4o-mini`.

### Supabase вместо Docker

Подойдёт любой hosted Postgres с pgvector, в том числе Supabase. В SQL Editor выполните `create extension if not exists vector` и положите connection string в `DATABASE_URL`. Отдельного Supabase-клиента в курсе нет: уроки говорят с Postgres напрямую.

Если Postgres не запущен, тесты с базой пропускаются и пишут, как его поднять. Нарезка текста, метрики и SQL-guard работают без базы.

## Карта уроков

- [ ] [01. Основы SQL](lessons/01-sql-basics/README.md) — CRM, фильтры, соединения, агрегации, индексы
- [ ] [02. SQL из Python](lessons/02-sql-from-python/README.md) — psycopg, параметры, транзакции, миграции
- [ ] [03. Эмбеддинги и pgvector](lessons/03-embeddings-pgvector/README.md) — две нарезки, косинусный поиск
- [ ] [04. RAG-пайплайн](lessons/04-rag-pipeline/README.md) — гибридный поиск, реранкер, цитаты
- [ ] [05. Оценки](lessons/05-evals/README.md) — hit-rate, MRR, судья, сравнение нарезок
- [ ] [06. Text-to-SQL, по желанию](lessons/06-text-to-sql/README.md) — только чтение и allowlist таблиц

Один и тот же корпус: четыре клиента, шесть сделок, двадцать заметок в `sql/seed.sql`.

## Заготовки и эталон

```bash
uv run pytest                         # заготовки
uv run pytest --solutions             # эталон
SOLUTIONS=1 uv run pytest             # то же через переменную
uv run pytest lessons/01-sql-basics   # один урок
```

С чего начать урок 1: откройте `lessons/01-sql-basics/starter.py`, допишите функции и гоняйте `uv run pytest lessons/01-sql-basics`, пока тесты этого урока не станут зелёными. Эталон смотрите после своей попытки: `uv run pytest lessons/01-sql-basics --solutions`.
