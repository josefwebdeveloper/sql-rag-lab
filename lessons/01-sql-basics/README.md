# 01. Основы SQL

Схема CRM лежит в `sql/schema.sql`, данные в `sql/seed.sql`. Три таблицы: `customers`, `deals`, `notes`. Сделка принадлежит клиенту, заметка может быть привязана к сделке или только к клиенту.

В TypeScript это те же связи, что `customer Deals[]` и `deal Customer` в Prisma. `WHERE` — это `filter`, `JOIN` — `include` с relation, `GROUP BY` плюс `SUM` — `groupBy` и `reduce`. Разница в том, что план выполнения можно прочитать через `EXPLAIN`, а не надеяться на логи Prisma.

Индекс на `deals(customer_id)` нужен запросам «все сделки клиента». На двадцати строках планировщик часто выбирает `Seq Scan`: перебрать таблицу дешевле, чем идти в индекс. Тест на время проверки выключает sequential scan (`SET enable_seqscan = off`), чтобы индекс был виден. У себя в `psql` вы можете увидеть Seq Scan, и это нормально, пока таблица крошечная.

## Что написать

Функции в `starter.py` возвращают `(sql, params)`. В SQL только плейсхолдер `%s`, значение уходит в `params`. Склеивать строку с email или названием компании нельзя: это тот же класс ошибки, что `` prisma.$queryRawUnsafe(`... ${email}`) ``.

- `customers_by_company` — `id, name, email`
- `deals_with_customer` — сделка и имя клиента
- `revenue_by_stage` — стадия, число сделок, сумма
- `open_pipeline_by_customer` — сумма сделок не в `won` и не в `lost`
- `index_statements` — индексы `deals_customer_id_idx` и `notes_customer_id_idx`
- `deals_for_customer` — сделки одного клиента, чтобы сработал индекс

```bash
uv run pytest lessons/01-sql-basics
uv run pytest lessons/01-sql-basics --solutions
```
