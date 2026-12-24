"""Comprueba index.html: etiquetas cerradas, archivos locales presentes y textos en los dos idiomas."""
import pathlib
import sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.ids, self.anchors = [], [], set(), []
        self.langs = {"en": 0, "es": 0}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in VOID:
            self.stack.append(tag)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if attrs.get("data-l") in self.langs:
            self.langs[attrs["data-l"]] += 1
        for name in ("href", "src"):
            url = attrs.get(name)
            if not url:
                continue
            if url.startswith("#"):
                self.anchors.append(url[1:])
            elif "://" not in url and not url.startswith(("mailto:", "tel:", "data:", "//")):
                if not (ROOT / url.split("?")[0].split("#")[0]).exists():
                    self.errors.append(f"no existe {url}")
            elif url.startswith("http://"):
                self.errors.append(f"enlace sin https: {url}")

    def handle_startendtag(self, tag, attrs):
        depth = len(self.stack)
        self.handle_starttag(tag, attrs)
        del self.stack[depth:]

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"línea {self.getpos()[0]}: </{tag}> no cierra {self.stack[-1:] or 'nada'}")
        else:
            self.stack.pop()


page = Page()
page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
page.errors += [f"sin cerrar: {t}" for t in page.stack]
page.errors += [f"ancla sin destino: #{a}" for a in page.anchors if a and a not in page.ids]
if page.langs["en"] != page.langs["es"]:
    page.errors.append(f"textos en inglés y español descuadrados: {page.langs}")
print("\n".join(page.errors) or f"OK {page.langs}")
sys.exit(bool(page.errors))
