# 02. SQL из Python

psycopg выполняет ровно тот SQL, который вы написали. SQLAlchemy был бы ближе к Prisma: модели, сессии, миграции Alembic. Здесь оставлен psycopg, чтобы запрос не прятался за query builder.

Параметр `%s` драйвер отправляет отдельно от текста. Строка вроде `f"WHERE email = '{email}'"` ломается на кавычке и открывает инъекцию. Это prepared statement, не конкатенация.

Транзакция здесь — граница `with conn.transaction()`. Если внутри уже есть транзакция (так устроены тесты), psycopg откроет savepoint. Ошибка внешнего ключа откатывает savepoint, а не всю сессию. Функции **не вызывают** `commit()`: транзакцией владеет вызывающий код. В скрипте миграций commit будет снаружи.

Миграции лежат в `migrations/`. `001_crm.sql` создаёт CRM, `002_deal_owner.sql` добавляет `deals.owner_email`. Раннер записывает имя файла в `schema_migrations` и второй раз тот же файл не применяет. Порядок — сортировка имени. Несколько операторов в файле нужно разрезать: `lab.sql.split_sql`, потому что `cursor.execute` принимает один оператор.

## Что написать

- `connect`
- `fetch_customer_by_email`
- `insert_note` — вернуть `id`, не коммитить
- `reassign_deal` — обновить `customer_id` и вставить заметку; чужой id клиента откатывает оба шага
- `apply_migrations`

```bash
uv run pytest lessons/02-sql-from-python
uv run pytest lessons/02-sql-from-python --solutions
```
