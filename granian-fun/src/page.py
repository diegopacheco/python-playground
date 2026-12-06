from html import escape

from tasks import Task

STYLE = """
:root { --bg: #f6f7fb; --card: #fff; --text: #1f2333; --muted: #667; --faint: #99a; --border: #ccd;
  --accent: #4f5bd5; --soft: #eef; --danger-bg: #fde8e8; --danger: #c0392b; --shadow: #0001; }
:root.dark { --bg: #14161f; --card: #1f2230; --text: #e6e8f0; --muted: #a0a4b8; --faint: #6b6f85; --border: #343850;
  --accent: #8b93ff; --soft: #2a2e45; --danger-bg: #3a2024; --danger: #ff8a80; --shadow: #0006; }
body { font-family: system-ui, sans-serif; background: var(--bg); color: var(--text); margin: 0; }
main { max-width: 720px; margin: 40px auto; padding: 0 20px; }
header { display: flex; justify-content: space-between; align-items: center; }
h1 { margin-bottom: 4px; }
p.sub { color: var(--muted); margin-top: 0; }
.stats { display: flex; gap: 12px; margin: 24px 0; }
.stat { flex: 1; background: var(--card); border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px var(--shadow); }
.stat b { display: block; font-size: 28px; }
form { display: flex; gap: 8px; margin-bottom: 16px; }
input { flex: 1; padding: 10px; border: 1px solid var(--border); border-radius: 8px; font-size: 15px; background: var(--card); color: var(--text); }
button { padding: 8px 14px; border: 0; border-radius: 8px; background: var(--accent); color: #fff; cursor: pointer; }
button.ghost { background: var(--soft); color: var(--accent); }
button.danger { background: var(--danger-bg); color: var(--danger); }
ul { list-style: none; padding: 0; }
li { display: flex; align-items: center; gap: 8px; background: var(--card); border-radius: 10px; padding: 12px; margin-bottom: 8px; box-shadow: 0 1px 3px var(--shadow); }
li span { flex: 1; }
li.done span { text-decoration: line-through; color: var(--faint); }
.empty { color: var(--faint); text-align: center; padding: 24px; }
footer a { color: var(--accent); margin-right: 12px; }
#theme { position: relative; display: flex; align-items: center; justify-content: space-between;
  width: 60px; height: 30px; padding: 0 7px; border-radius: 999px; }
#theme svg { position: relative; z-index: 1; display: block; width: 16px; height: 16px; }
#theme .knob { position: absolute; top: 3px; left: 3px; width: 24px; height: 24px; border-radius: 50%;
  background: var(--card); box-shadow: 0 1px 3px var(--shadow); transition: transform 0.2s; }
:root.dark #theme .knob { transform: translateX(30px); }
"""

MOON = (
    '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
    '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
)

SUN = (
    '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
    '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4'
    'M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
)

THEME = """
if (localStorage.getItem("theme") === "dark") document.documentElement.classList.add("dark");
"""

SCRIPT = """
function paintTheme() {
  const dark = document.documentElement.classList.contains("dark");
  const label = dark ? "Switch to light mode" : "Switch to dark mode";
  const button = document.getElementById("theme");
  button.setAttribute("aria-label", label);
  button.title = label;
  button.setAttribute("aria-checked", String(dark));
}
document.getElementById("theme").addEventListener("click", () => {
  const dark = document.documentElement.classList.toggle("dark");
  localStorage.setItem("theme", dark ? "dark" : "light");
  paintTheme();
});
paintTheme();
async function send(method, path, body) {
  await fetch(path, { method, body: body === undefined ? undefined : JSON.stringify(body) });
  location.reload();
}
function toggle(button) {
  const task = button.closest("li").dataset;
  send("PUT", "/tasks/" + task.id, { title: task.title, done: task.done !== "true" });
}
function remove(button) {
  send("DELETE", "/tasks/" + button.closest("li").dataset.id);
}
document.getElementById("add").addEventListener("submit", (event) => {
  event.preventDefault();
  const title = document.getElementById("title").value;
  if (title.trim()) send("POST", "/tasks", { title });
});
"""


def render_task(task: Task) -> str:
    title = escape(task.title)
    state = "done" if task.done else "open"
    toggle = "Reopen" if task.done else "Done"
    return (
        f'<li class="{state}" data-id="{task.id}" data-title="{title}" data-done="{str(task.done).lower()}">'
        f'<span>{title}</span>'
        f'<button class="ghost" onclick="toggle(this)">{toggle}</button>'
        f'<button class="danger" onclick="remove(this)">Delete</button></li>'
    )


def render_page(tasks: list[Task]) -> str:
    done = sum(1 for task in tasks if task.done)
    items = "".join(render_task(task) for task in tasks) or '<li class="empty">No tasks yet, add one above.</li>'
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Granian Fun</title><style>{STYLE}</style><script>{THEME}</script></head>
<body><main>
<header><h1>Granian Fun</h1><button id="theme" class="ghost" role="switch" aria-checked="false" aria-label="Switch theme"><span class="knob"></span>{SUN}{MOON}</button></header>
<p class="sub">Tasks rendered by Python, served by Granian over RSGI.</p>
<div class="stats">
<div class="stat"><b>{len(tasks)}</b>total</div>
<div class="stat"><b>{len(tasks) - done}</b>open</div>
<div class="stat"><b>{done}</b>done</div>
</div>
<form id="add"><input id="title" placeholder="What needs doing?" autofocus><button>Add</button></form>
<ul>{items}</ul>
<footer><a href="/health">/health</a><a href="/tasks">/tasks</a></footer>
</main><script>{SCRIPT}</script></body>
</html>"""
