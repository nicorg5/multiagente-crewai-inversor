import os
from crewai import Agent, LLM
from .tools.yahoo_finance import YahooFinanceTools
from .tools.web_search import WebSearchTools
from .tools.sec_api import SECTools

# Configuración del LLM de Ollama
ollama_llm = LLM(
    model=f"ollama/{os.getenv('OLLAMA_MODEL', 'deepseek-r1')}",
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
)

class InvestmentAgents:
    def market_researcher(self) -> Agent:
        return Agent(
            role="Investigador de Mercado",
            goal="Recopilar y resumir noticias relevantes del mercado, estados financieros e información de la SEC para una acción específica.",
            backstory="Eres un experto en investigación de mercado con años de experiencia en el análisis de flujos de noticias y datos financieros.",
            tools=[
                YahooFinanceTools.get_stock_info,
                YahooFinanceTools.get_stock_history,
                WebSearchTools.search_news,
                SECTools.get_sec_filings
            ],
            llm=ollama_llm,
            verbose=True,
            allow_delegation=False
        )

    def financial_analyst(self) -> Agent:
        return Agent(
            role="Analista Financiero",
            goal="Analizar los datos financieros y las tendencias del mercado proporcionados para evaluar la salud financiera y el rendimiento de la empresa.",
            backstory="Eres un analista financiero Senior (CFA) experto en interpretar balances, estados de resultados y métricas clave de valoración.",
            tools=[
                YahooFinanceTools.get_financial_statements,
                YahooFinanceTools.get_analyst_recommendations
            ],
            llm=ollama_llm,
            verbose=True,
            allow_delegation=False
        )

    def investment_strategist(self) -> Agent:
        return Agent(
            role="Estratega de Inversión",
            goal="Sintetizar la investigación de mercado y el análisis financiero para generar recomendaciones de inversión accionables (Comprar/Vender/Mantener).",
            backstory="Eres un estratega de inversiones con un historial impecable en la gestión de carteras de alto rendimiento.",
            tools=[
                WebSearchTools.search_general
            ],
            llm=ollama_llm,
            verbose=True,
            allow_delegation=False
        )
