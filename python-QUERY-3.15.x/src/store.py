from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Lock

MAX_TITLE = 120
MAX_BODY = 2000
MAX_QUERY = 200
DEFAULT_LIMIT = 20
MAX_LIMIT = 100


class NoteError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class Note:
    id: int
    title: str
    body: str
    created_at: str


@dataclass(frozen=True, slots=True)
class Search:
    terms: tuple[str, ...]
    limit: int


def clean_text(value: object, field: str, limit: int, required: bool) -> str:
    if not isinstance(value, str):
        raise NoteError(f"{field} must be a string")
    text = value.strip()
    if required and not text:
        raise NoteError(f"{field} is required")
    if len(text) > limit:
        raise NoteError(f"{field} must have at most {limit} characters")
    return text


def parse_search(payload: dict[str, object]) -> Search:
    text = clean_text(payload.get("text", ""), "text", MAX_QUERY, required=False)
    limit = payload.get("limit", DEFAULT_LIMIT)
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= MAX_LIMIT:
        raise NoteError(f"limit must be an integer between 1 and {MAX_LIMIT}")
    return Search(tuple(text.casefold().split()), limit)


def matches(note: Note, terms: tuple[str, ...]) -> bool:
    haystack = f"{note.title} {note.body}".casefold()
    return all(term in haystack for term in terms)


class NoteStore:
    def __init__(self) -> None:
        self._notes: dict[int, Note] = {}
        self._next_id = 1
        self._lock = Lock()

    def all(self) -> list[Note]:
        with self._lock:
            return sorted(self._notes.values(), key=lambda note: note.id, reverse=True)

    def search(self, search: Search) -> list[Note]:
        return [note for note in self.all() if matches(note, search.terms)][: search.limit]

    def add(self, title: object, body: object) -> Note:
        clean_title = clean_text(title, "title", MAX_TITLE, required=True)
        clean_body = clean_text(body, "body", MAX_BODY, required=False)
        with self._lock:
            note = Note(self._next_id, clean_title, clean_body, datetime.now(UTC).isoformat(timespec="seconds"))
            self._notes[note.id] = note
            self._next_id += 1
            return note

    def delete(self, note_id: int) -> bool:
        with self._lock:
            return self._notes.pop(note_id, None) is not None
