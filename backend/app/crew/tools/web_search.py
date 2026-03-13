import time
from duckduckgo_search import DDGS
from crewai.tools import tool

class WebSearchTools:

    @tool("search_news")
    def search_news(query: str):
        """
        Busca noticias recientes sobre un tema o empresa específica.
        Útil para obtener las últimas noticias del mercado y eventos relevantes.
        """
        try:
            time.sleep(1)  # Rate limiting
            with DDGS() as ddgs:
                results = list(ddgs.news(query, max_results=5))
            if not results:
                return f"No se encontraron noticias para: {query}"
            return results
        except Exception as e:
            return f"Error en búsqueda de noticias: {str(e)}"

    @tool("search_general")
    def search_general(query: str):
        """
        Realiza una búsqueda general en la web para obtener información contextual.
        Útil para buscar precios de acciones, información de mercado, análisis financieros.
        """
        try:
            time.sleep(1)  # Rate limiting
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=5))
            if not results:
                return f"No se encontraron resultados para: {query}. Intenta con otros términos de búsqueda."
            return results
        except Exception as e:
            return f"Error en búsqueda web: {str(e)}"
