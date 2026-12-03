# 06. Text-to-SQL

Модель предлагает SQL по вопросу. Выполнять его как есть нельзя: в ответе может оказаться `DELETE`, вторая команда через `;` или таблица не из CRM.

Guard — это allowlist перед `execute`, тот же приём, что проверка входных данных до `` prisma.$executeRaw ``. Правила:

- ровно один оператор;
- только чтение: `SELECT` или `UNION` / `INTERSECT` / `EXCEPT` из таких `SELECT`;
- никакого `SELECT INTO`, `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, меняющих CTE;
- таблицы только `customers`, `deals`, `notes` (CTE с локальным именем можно);
- схема только пустая или `public` — `pg_catalog` и чужие схемы отбрасываются;
- нет `pg_sleep`, `pg_read_file`, `lo_import`, `dblink`.

Промпт со схемой уже лежит в `lab/crm.py`. `generate_sql` просит модель вернуть один `SELECT` и снимает markdown-ограждение, если оно есть. `ask` прогоняет текст через guard, включает `SET LOCAL transaction_read_only = on` и возвращает список словарей. Commit по-прежнему на вызывающем.

Даже если guard пропустит ошибку, read-only транзакция Postgres не даст записать данные. Два слоя, как middleware и проверка в базе.

Тесты подсовывают фейковый клиент, в том числе с `DELETE`. Клиент в этом уроке обязателен, поэтому тесты не открывают сеть. Для живого прогона передайте свой `OpenAI()` и ключ `OPENAI_API_KEY` в окружении.

## Что написать

- `guard_sql` — кидает `UnsafeSQLError`
- `generate_sql`
- `ask`

```bash
uv run pytest lessons/06-text-to-sql
uv run pytest lessons/06-text-to-sql --solutions
```
