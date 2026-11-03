PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Notes</title>
<style>
  :root { --bg: #f6f7fb; --card: #ffffff; --ink: #1d2433; --muted: #6b7385; --accent: #3b5bdb; --line: #e3e6ef; --danger: #c92a2a; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background: var(--bg); color: var(--ink); }
  main { max-width: 720px; margin: 0 auto; padding: 32px 16px; }
  h1 { margin: 0 0 4px; font-size: 28px; }
  p.sub { margin: 0 0 24px; color: var(--muted); }
  form, article { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 16px; }
  form { display: grid; gap: 10px; margin-bottom: 24px; }
  input, textarea { font: inherit; padding: 10px 12px; border: 1px solid var(--line); border-radius: 8px; width: 100%; }
  textarea { min-height: 90px; resize: vertical; }
  button { font: inherit; border: 0; border-radius: 8px; padding: 10px 14px; cursor: pointer; }
  button.add { background: var(--accent); color: #fff; justify-self: start; }
  button.del { background: transparent; color: var(--danger); padding: 4px 8px; }
  .error { color: var(--danger); min-height: 1em; margin: 0; }
  #search { grid-template-columns: 1fr auto; }
  #search .error { grid-column: 1 / -1; }
  #request { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 16px; margin-bottom: 24px; }
  #request h3 { margin: 0 0 8px; font-size: 14px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  #request pre { margin: 0; padding: 12px; background: #1d2433; color: #e3e6ef; border-radius: 8px; font: 13px ui-monospace, Menlo, monospace; white-space: pre-wrap; overflow-wrap: anywhere; }
  #request .method { color: #ffd43b; font-weight: 700; }
  #request-status { margin: 8px 0 0; font: 13px ui-monospace, Menlo, monospace; color: var(--muted); }
  #notes { display: grid; gap: 12px; }
  article header { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  article h2 { margin: 0; font-size: 18px; overflow-wrap: anywhere; }
  article p { margin: 8px 0; white-space: pre-wrap; overflow-wrap: anywhere; }
  article time, .empty { color: var(--muted); font-size: 13px; }
</style>
</head>
<body>
<main>
  <h1>Notes</h1>
  <p class="sub">Search with the HTTP QUERY method on Python 3.15</p>
  <form id="form">
    <input id="title" placeholder="Title" maxlength="120" required>
    <textarea id="body" placeholder="Write something" maxlength="2000"></textarea>
    <button class="add" type="submit">Add note</button>
    <p id="error" class="error"></p>
  </form>
  <form id="search">
    <input id="text" type="search" placeholder="Search notes" maxlength="200">
    <button class="add" type="submit">Search</button>
    <p id="search-error" class="error"></p>
  </form>
  <section id="request">
    <h3>HTTP request sent</h3>
    <pre><span class="method" id="request-method"></span> <span id="request-line"></span>
<span id="request-headers"></span>

<span id="request-body"></span></pre>
    <p id="request-status"></p>
  </section>
  <section id="notes"></section>
</main>
<script>
  const notes = document.getElementById("notes");
  const error = document.getElementById("error");
  const searchError = document.getElementById("search-error");
  const text = document.getElementById("text");

  function card(note) {
    const article = document.createElement("article");
    const header = document.createElement("header");
    const title = document.createElement("h2");
    const remove = document.createElement("button");
    const body = document.createElement("p");
    const time = document.createElement("time");
    title.textContent = note.title;
    remove.textContent = "Delete";
    remove.className = "del";
    remove.onclick = async () => { await fetch(`/api/notes/${note.id}`, { method: "DELETE" }); load(); };
    body.textContent = note.body;
    time.textContent = new Date(note.created_at).toLocaleString();
    header.append(title, remove);
    article.append(header, body, time);
    return article;
  }

  function showRequest(method, path, headers, body) {
    document.getElementById("request-method").textContent = method;
    document.getElementById("request-line").textContent = `${path} HTTP/1.1`;
    document.getElementById("request-headers").textContent = Object.entries(headers).map(([key, value]) => `${key}: ${value}`).join("\\n");
    document.getElementById("request-body").textContent = JSON.stringify(body, null, 2);
  }

  function showStatus(response, detail, started) {
    const millis = Math.round(performance.now() - started);
    document.getElementById("request-status").textContent = `\\u2192 ${response.status} ${response.statusText} \\u00b7 ${detail} \\u00b7 ${millis} ms`;
  }

  async function load() {
    const headers = { "Content-Type": "application/json" };
    const query = { text: text.value, limit: 20 };
    showRequest("QUERY", "/api/notes", headers, query);
    const started = performance.now();
    const response = await fetch("/api/notes", { method: "QUERY", headers, body: JSON.stringify(query) });
    if (!response.ok) {
      const message = (await response.json()).error;
      showStatus(response, message, started);
      searchError.textContent = message;
      return;
    }
    searchError.textContent = "";
    const list = await response.json();
    showStatus(response, `${list.length} notes`, started);
    notes.replaceChildren(...list.map(card));
    if (!list.length) notes.innerHTML = '<p class="empty">No notes found.</p>';
  }

  document.getElementById("form").onsubmit = async (event) => {
    event.preventDefault();
    const response = await fetch("/api/notes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: document.getElementById("title").value, body: document.getElementById("body").value }),
    });
    if (!response.ok) { error.textContent = (await response.json()).error; return; }
    error.textContent = "";
    event.target.reset();
    load();
  };

  document.getElementById("search").onsubmit = (event) => { event.preventDefault(); load(); };
  text.oninput = load;

  load();
</script>
</body>
</html>
"""
