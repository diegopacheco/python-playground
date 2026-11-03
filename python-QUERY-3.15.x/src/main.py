import os

from server import NotesServer
from store import NoteStore

SEED = [
    ("HTTP QUERY method", "Safe and idempotent like GET, but the query goes in the request body."),
    ("Python 3.15", "Typed web app on the standard library, run with uv."),
    ("Groceries", "Coffee, bread, eggs and olive oil."),
    ("Reading list", "Designing Data-Intensive Applications and the HTTP semantics RFC."),
]


def seeded_store() -> NoteStore:
    store = NoteStore()
    for title, body in SEED:
        store.add(title, body)
    return store


def main() -> None:
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8080"))
    with NotesServer((host, port), seeded_store()) as server:
        print(f"notes app on http://{host}:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
