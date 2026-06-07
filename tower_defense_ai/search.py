import os
import urllib.parse
import urllib.request

class InternetSearchAgent:
    def __init__(self) -> None:
        self.provider = os.environ.get("SEARCH_PROVIDER", "duckduckgo")

    def search(self, query: str) -> str:
        if self.provider.lower() == "duckduckgo":
            return self._duckduckgo_search(query)
        return "Recherche non prise en charge pour le moment."

    def _duckduckgo_search(self, query: str) -> str:
        try:
            encoded = urllib.parse.urlencode({"q": query})
            url = f"https://html.duckduckgo.com/html/?{encoded}"
            with urllib.request.urlopen(url, timeout=5) as response:
                text = response.read(10000).decode(errors="ignore")
                snippet_start = text.find("<title>")
                if snippet_start != -1:
                    snippet_end = text.find("</title>", snippet_start)
                    return "Résultat de recherche récupéré avec succès." if snippet_end != -1 else "Recherche effectuée, mais le contenu n'a pas pu être analysé."
            return "Recherche effectuée, mais la page n'a pas pu être lue correctement."
        except Exception:
            return "Impossible d'accéder à Internet depuis cet environnement."
