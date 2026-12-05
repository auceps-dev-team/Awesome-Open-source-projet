"""Point d'entrée : python -m aosp <commande> [options]

  find      chercher la meilleure référence de départ
  brief     fiche de départ Markdown structurée par les 4 questions de direction
  scrape    collecter les nouveautés des sources (pages, sitemaps, liste awesome, topics GitHub)
  enrich    vérifier licence / dernier commit / étoiles (git ou GitHub GraphQL)
  build     fusionner sources + enrichissement, reconstruire l'index
  readme    régénérer README.md et liste/*.md
  eval      mesurer la qualité du classement sur les requêtes de contrôle
  journal   consigner une décision (add), la clore (close), voir les stats (stats)
"""
import sys

from .store import utf8_stdio


def main(argv=None):
    utf8_stdio()
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "find":
        from .search import main as m
        return m(rest, mode="find")
    if cmd == "brief":
        from .search import main as m
        return m(rest, mode="brief")
    mods = {"scrape": "scrape", "enrich": "enrich", "build": "build", "readme": "readme", "eval": "evaluate", "journal": "journal"}
    if cmd not in mods:
        print(f"Commande inconnue : {cmd}\n{__doc__}", file=sys.stderr)
        return 2
    import importlib
    return importlib.import_module(f".{mods[cmd]}", __package__).main(rest)


def find_main():
    return main(["find", *sys.argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
