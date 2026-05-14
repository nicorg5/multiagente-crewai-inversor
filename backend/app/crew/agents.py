import logging
from typing import Optional
from crewai import Agent
from ..llm.provider import LLMProvider
from .tools.yahoo_finance import YahooFinanceTools
from .tools.web_search import WebSearchTools
from .tools.sec_api import SECTools
from .tools.sp500_analysis import SP500Tools
from .tools.technical_analysis import TechnicalAnalysisTools

logger = logging.getLogger(__name__)


class InvestmentAgents:
    """
    Investment analysis agents that use a pluggable LLM provider.

    All agents receive the same LLM provider instance, allowing switching between
    different providers (Groq, Ollama Cloud, etc.) without changing agent logic.

    Example:
        ```python
        from app.llm import LLMProviderFactory
        from app.crew.agents import InvestmentAgents

        provider = LLMProviderFactory.create_provider()
        agents = InvestmentAgents(llm_provider=provider)

        researcher = agents.market_researcher()
        analyst = agents.financial_analyst()
        strategist = agents.investment_strategist()
        ```
    """

    def __init__(self, llm_provider: LLMProvider):
        """
        Initialize InvestmentAgents with an LLM provider.

        Args:
            llm_provider (LLMProvider): The LLM provider instance to use for all agents.

        Raises:
            ValueError: If llm_provider is None.
        """
        if not llm_provider:
            raise ValueError("llm_provider must not be None")

        self.llm_provider = llm_provider
        self.llm = llm_provider.get_llm()
        logger.info(
            f"InvestmentAgents initialized with provider: "
            f"{llm_provider.get_config().get('provider', 'unknown')}"
        )

    def market_researcher(self) -> Agent:
        """
        Create the Market Researcher agent.

        This agent gathers and summarizes relevant market news, financial statements,
        and SEC filings for a specific stock.

        Returns:
            Agent: Configured Market Researcher agent.
        """
        return Agent(
            role="Investigador de Mercado",
            goal="Recopilar y resumir noticias relevantes del mercado, estados financieros e información de la SEC para una acción específica.",
            backstory="Eres un experto en investigación de mercado con años de experiencia en el análisis de flujos de noticias y datos financieros.",
            tools=[
                YahooFinanceTools.get_stock_info,
                YahooFinanceTools.get_stock_history,
                WebSearchTools.search_news,
                SECTools.get_sec_filings,
                SP500Tools.get_sp500_overview,
                SP500Tools.get_sp500_performance,
            ],
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )

    def financial_analyst(self) -> Agent:
        """
        Create the Financial Analyst agent.

        This agent analyzes financial data and market trends to evaluate
        company financial health and performance.

        Returns:
            Agent: Configured Financial Analyst agent.
        """
        return Agent(
            role="Analista Financiero",
            goal="Analizar los datos financieros y las tendencias del mercado proporcionados para evaluar la salud financiera y el rendimiento de la empresa.",
            backstory="Eres un analista financiero Senior (CFA) experto en interpretar balances, estados de resultados y métricas clave de valoración.",
            tools=[
                YahooFinanceTools.get_financial_statements,
                YahooFinanceTools.get_analyst_recommendations,
                TechnicalAnalysisTools.calculate_moving_averages,
                TechnicalAnalysisTools.calculate_volatility,
                TechnicalAnalysisTools.calculate_support_resistance,
            ],
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )

    def investment_strategist(self) -> Agent:
        """
        Create the Investment Strategist agent.

        This agent synthesizes market research and financial analysis to generate
        actionable investment recommendations (Buy/Sell/Hold).

        Returns:
            Agent: Configured Investment Strategist agent.
        """
        return Agent(
            role="Estratega de Inversión",
            goal="Sintetizar la investigación de mercado y el análisis financiero para generar recomendaciones de inversión accionables (Comprar/Vender/Mantener).",
            backstory="Eres un estratega de inversiones con un historial impecable en la gestión de carteras de alto rendimiento. Siempre usas tus herramientas para obtener datos reales antes de responder.",
            tools=[
                WebSearchTools.search_general,
                WebSearchTools.search_news,
                YahooFinanceTools.get_stock_info,
                YahooFinanceTools.get_stock_history,
                SP500Tools.get_sp500_overview,
                SP500Tools.get_sp500_performance,
                SP500Tools.get_sp500_sectors,
                TechnicalAnalysisTools.calculate_moving_averages,
                TechnicalAnalysisTools.calculate_volatility,
                TechnicalAnalysisTools.calculate_support_resistance,
            ],
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )
