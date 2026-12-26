"""Render a self-contained, read-only snapshot. No HTTP listener or runtime CDN."""
import json
import tempfile
import webbrowser
from pathlib import Path


def arguments(sub):
    p = sub.add_parser("viewer", help="Open the private conversation graph in a browser")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--scope")
    group.add_argument("--all", action="store_true")
    group.add_argument("--demo", action="store_true")
    p.add_argument("--output", type=Path)
    p.add_argument("--no-open", action="store_true")


def render(data):
    html = (Path(__file__).parent / "assets/viewer.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    return html.replace("__GRAPH_DATA__", payload)


def run(a, config, docs, rows, current, scopes):
    if a.demo:
        data = json.loads((Path(__file__).parent / "assets/demo.json").read_text(encoding="utf-8"))
    else:
        scope = "*" if a.all else a.scope or current()
        if scope not in {"core", "*", *scopes().values()}:
            raise ValueError("Unknown scope")
        allowed = {scope, "core"}
        visible = {k: v for k, v in docs.items() if a.all or v["scope"] in allowed}
        records = {k: dict(v, links={kind: [t for t in ids if t in visible]
                                    for kind, ids in v["links"].items()}) for k, v in visible.items()}
        data = dict(name=config["name"], scope=scope, records=records,
                    messages={k: v for k, v in rows.items() if a.all or v["scope"] in allowed})
    html = render(data)
    if a.output:
        path = a.output.absolute()
        if path.suffix.lower() != ".html":
            raise ValueError("Expected new .html file")
        with path.open("x", encoding="utf-8") as file:
            file.write(html)
    else:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", prefix="brain-",
                                        suffix=".html", delete=False) as file:
            path = Path(file.name)
            file.write(html)
    print("Private snapshot (delete when finished):", path)
    if not a.no_open:
        if not webbrowser.open(path.as_uri(), new=2):
            print("Open this local file in your browser.")
