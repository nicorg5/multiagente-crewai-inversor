from crewai.tools import tool
import requests

class SECTools:
    
    @tool("get_sec_filings")
    def get_sec_filings(ticker: str):
        """
        Busca los informes más recientes de la SEC (10-K, 10-Q) para una empresa.
        Nota: Esta es una implementación simplificada que busca enlaces relacionados.
        """
        # En una versión real, usaríamos la API de sec.gov o un wrapper como sec-api
        return f"Buscando informes 10-K y 10-Q para {ticker} en SEC EDGAR..."
