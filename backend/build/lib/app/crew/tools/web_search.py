from duckduckgo_search import DDGS
from crewai.tools import tool

class WebSearchTools:
    
    @tool("search_news")
    def search_news(query: str):
        """
        Busca noticias recientes sobre un tema o empresa específica.
        """
        with DDGS() as ddgs:
            results = [r for r in ddgs.news(query, max_results=5)]
        return results

    @tool("search_general")
    def search_general(query: str):
        """
        Realiza una búsqueda general en la web para obtener información contextual.
        """
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
        return results
