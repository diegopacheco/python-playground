# python-QUERY-3.15.x

A notes web app on Python 3.15 that searches with the HTTP `QUERY` method. A browser UI and a standard library backend are served from the same process. The search criteria travel as JSON in the request body, and the method stays safe and idempotent like `GET`.

## How it Works?

1. `src/main.py` starts a `ThreadingHTTPServer` seeded with a few notes.
2. `GET /` serves the single page UI from `src/page.py`.
3. Typing in the search box sends `QUERY /api/notes` with `{"text": "...", "limit": 20}` in the body.
4. `http.server` dispatches any method name to `do_<METHOD>`, so `do_QUERY` handles it without extra libraries.
5. `parse_search` validates the body, splits the text into terms, and `NoteStore.search` returns the notes that contain every term in the title or body, newest first.
6. Adding and deleting notes use `POST` and `DELETE`. The list is then reloaded through `QUERY`.

## Architecture

![architecture](docs/architecture.svg)

## Features

* **Search with HTTP `QUERY`**: the criteria go in a JSON body instead of a URL query string, so they are not length limited or logged in URLs.
* **Safe and idempotent**: `QUERY` only reads data and never changes the store.
* **All terms must match**: each extra word narrows the results.
* **Case-insensitive**: matching uses `casefold()`.
* **`limit` from 1 to 100**: keeps responses small.
* **Validation**: a bad body returns `400`, and a body that is not JSON returns `415`.
* **Live search**: the UI searches on every keystroke.
* **Request panel**: the UI shows the exact `QUERY` request it sent (method, path, headers, JSON body) and the response status, note count and time.

## Stack

* **Python 3.15**: the runtime this project targets.
* **http.server**: the standard library has no special `QUERY` support, but it dispatches any method to `do_QUERY`.
* **uv**: installs Python and runs the app and tests.
* **ty**: type checks `src` and `tests`.
* **unittest**: tests the real server over sockets with no extra dependency.

## Contracts/APIs

| Method | Path | Body | Response |
|---|---|---|---|
| `GET` | `/` | - | HTML UI |
| `GET` | `/health` | - | `{"status": "UP"}` |
| `GET` | `/api/notes` | - | all notes |
| `QUERY` | `/api/notes` | `{"text": "coffee bread", "limit": 20}` | matching notes, `400` / `415` on bad input |
| `POST` | `/api/notes` | `{"title": "...", "body": "..."}` | `201` created note |
| `DELETE` | `/api/notes/{id}` | - | `204`, `404` when missing |

```bash
curl -X QUERY http://127.0.0.1:8080/api/notes \
  -H 'Content-Type: application/json' \
  -d '{"text": "http", "limit": 5}'
```

A note is `{"id": 1, "title": "...", "body": "...", "created_at": "2026-11-02T19:11:39+00:00"}`.

## Key data structures and design decisions

* `Note` and `Search` are frozen, slotted dataclasses. A search is parsed once into terms and a limit, then passed to the store.
* `NoteStore` keeps a `dict[int, Note]` behind a `Lock`, so the threaded server stays consistent.
* Search is a linear scan, which is enough for an in-memory store.
* `QUERY` reuses the `/api/notes` resource instead of a separate `/search` endpoint, because the method itself says the request is a query.

## How to run

```bash
./scripts/setup.sh
./scripts/start-all.sh
```

Open http://localhost:8080. The port is set in `scripts/ports.env`.

```bash
./scripts/test-all.sh
```

`test-all.sh` runs the unittest suite and the ty type check.

## Printscreens

All notes on load. The UI sends a `QUERY` with an empty text, which matches everything. The request panel shows that request and the `200 OK` with 4 notes.

![notes list](printscreens/notes-list.png)

Searching for `http` sends `QUERY /api/notes` with `{"text": "http"}`. The request panel shows the method, path, `Content-Type` header and the JSON body with `text` and `limit`. Only the two notes that mention HTTP come back.

![query search](printscreens/query-search.png)

## Scripts

All scripts live in `scripts/` and run from any directory of the repository.

| Script | What it does |
|---|---|
| `./scripts/setup.sh` | Installs dependencies and prepares the app |
| `./scripts/start-all.sh` | Starts every service and prints the full link of each one |
| `./scripts/status.sh` | Shows every service port as UP or DOWN |
| `./scripts/test-all.sh` | Runs every test suite |
| `./scripts/ui.sh` | Opens the UI in the browser |
| `./scripts/stop-all.sh` | Stops every service |

Ports are declared in `scripts/ports.env`.

```bash
./scripts/setup.sh
./scripts/start-all.sh
./scripts/status.sh
./scripts/ui.sh
./scripts/stop-all.sh
```
