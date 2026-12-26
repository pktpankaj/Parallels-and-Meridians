# Parallels & Meridians — Connected Work

Agent-first Business Operating System. Your People. Your Work. One Platform.

**Status:** M01 (foundation) is built. The other 39 modules are planned, some with a small working
base. `/platform/inventory/` in the app shows the real state of every screen.

## Run it locally

Needs Python 3.14 and Node 22 or newer. Built and tested on Python 3.14 and Node 26.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements/dev.txt
npm ci && npm run build
.venv/bin/python scripts/messages.py compile
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo      # prints the demo sign-in
.venv/bin/python manage.py runserver
```

This uses SQLite and runs background tasks inline. For the supported setup, install
`requirements/mysql.txt`, set the `DB_*` and `REDIS_URL` variables from `.env.example`, and start a worker:

```sh
.venv/bin/celery -A config worker -B
```

## Check it

```sh
.venv/bin/ruff check . && .venv/bin/ruff format --check .
.venv/bin/python scripts/messages.py check          # FR, ES, IT, DE complete
.venv/bin/python manage.py sync_catalogue --check   # module list matches docs/
.venv/bin/pytest -n 4                               # add DB_* for MySQL lock tests, REDIS_URL for the Redis limiter
```

### Browser tests

With the server running and `seed_demo --password "$E2E_PASSWORD"` done:

```sh
E2E_PASSWORD=... E2E_URL=http://127.0.0.1:8000 npx playwright test
```

They cover desktop, tablet and phone, light and dark, and WCAG 2.2 AA scans in Chrome.

## Read next

- [AGENTS.md](AGENTS.md): engineering contract for all modules
- [docs/modules/M01_FOUNDATION.md](docs/modules/M01_FOUNDATION.md): how the foundation works, how to add a module, known gaps
