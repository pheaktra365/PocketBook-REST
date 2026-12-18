# PocketBook REST

A monthly budget tracker with a Flask dashboard and a JSON API. Record income and expenses, set a spending limit, compare categories and export a month to CSV.

**Python · Flask · PostgreSQL · Postman**  
[Run locally](#run-locally) · [API](#json-api) · [Tests](#verify-the-project) · [Database schema](schema.sql)

![PocketBook dashboard showing a sample monthly budget, category totals and remaining funds](docs/dashboard.png)

*Example with fictional amounts. Monthly net is income minus expenses. Budget left is the spending limit minus expenses.*

## How a transaction works

A Food expense of `"12.50"` goes through [input validation](app.py) and becomes **1,250 cents** in [PostgreSQL](schema.sql). The API returns a two-decimal USD string. Integer storage keeps monthly sums exact. The browser form and JSON API share the same entries table.

## Run locally

Use Python 3.10+ and PostgreSQL. This single-user learning project has no user login. Keep it on localhost and use sample data.

1. Clone the project and install the dependencies in PowerShell.

   ```powershell
   git clone https://github.com/pheaktra365/PocketBook-REST.git
   cd PocketBook-REST
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   if (!(Test-Path .env)) { Copy-Item .env.example .env }
   ```

2. Create a local database and a login role with permission to create tables in its public schema. The [example configuration](.env.example) uses database `Pocketbook`, role `pocket_user` and port `5433`. Edit `.env` to match your installation, including the password. Keep it private.

3. Start Flask. [Database initialization](database.py) creates missing tables automatically.

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

Open [the dashboard](http://127.0.0.1:5051/) or [list entries as JSON](http://127.0.0.1:5051/api/entries). An empty list is expected on first use. [Start.bat](Start.bat) is an alternative Windows launcher. [SQLite import](migrate.py) is optional and only for an empty destination.

## JSON API

| Method | Path | Success |
| --- | --- | --- |
| GET | `/api/session` | 200 · CSRF token |
| GET | `/api/entries?month=2026-12` | 200 · list and count, omit month for all entries |
| POST | `/api/entries` | 201 · created entry and Location header |
| GET | `/api/entries/{id}` | 200 · one entry |
| PUT | `/api/entries/{id}` | 200 · updated entry |
| DELETE | `/api/entries/{id}` | 204 · empty response |

For writes, first call `GET /api/session`. Keep the session cookie and send the returned `csrf_token` in the `X-CSRF-Token` header. Refresh the session after a restart. CSRF protection does not authenticate users.

Send all four fields as `application/json` for POST and PUT.

```json
{
  "day": "2026-12-18",
  "kind": "Expense",
  "category": "Food",
  "amount": "12.50"
}
```

Use the ID returned by POST for subsequent requests. Invalid amounts return `400`, a missing or mismatched token returns `403`, a missing entry returns `404`, and an unsupported body format returns `415` with a valid token.

## Verify the project

| Check | Local result | Coverage |
| --- | --- | --- |
| [Python tests](test_app.py) | 11 passed | Amounts, dates, budgets, editing, deletion, CSV and invalid requests |
| [Postman collection](PocketBook-CRUD.postman_collection.json) | 8 passed | Session, list, create, read, update, verify, delete and confirm deletion |

Run the Python suite against a development database with permission to create temporary tables.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

With Flask running, import the collection into Postman. Run all eight requests in order with cookies enabled and one iteration. The final **404 is expected** because the test just deleted its own record. If interrupted, check the ID returned by step 3 before cleaning up any leftover test data.

## Author

[CHHORN Pheaktra](https://github.com/pheaktra365) · IT student at Asia Euro University · Phnom Penh, Cambodia
