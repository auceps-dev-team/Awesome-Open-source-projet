"""Mini-DOM en bibliothèque standard (html.parser) : assez pour lire des cartes de liste.

Pas de dépendance externe : le dépôt doit tourner partout, y compris sur un poste
sans accès aux registres de paquets.
"""
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "source", "track", "wbr", "path", "rect", "circle", "line", "polyline", "polygon"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or {})
        self.children = []
        self.parent = parent

    # --- lecture -------------------------------------------------------
    @property
    def classes(self):
        return set((self.attrs.get("class") or "").split())

    def get(self, name, default=None):
        return self.attrs.get(name, default)

    def text(self, sep=""):
        out = []
        for c in self.children:
            out.append(c if isinstance(c, str) else c.text(sep))
        return sep.join(out)

    def clean_text(self):
        return " ".join(self.text(" ").split())

    def iter(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.iter()

    def find_all(self, tag=None, cls=None, attr=None):
        """tag : nom de balise ; cls : classe CSS requise ; attr : (nom, prédicat)."""
        for n in self.iter():
            if tag and n.tag != tag:
                continue
            if cls and cls not in n.classes:
                continue
            if attr and not attr[1](n.attrs.get(attr[0])):
                continue
            yield n

    def find(self, tag=None, cls=None, attr=None):
        return next(self.find_all(tag, cls, attr), None)


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(html: str) -> Node:
    b = _Builder()
    b.feed(html)
    b.close()
    return b.root
