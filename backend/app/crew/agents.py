import os
import time
import logging
from crewai import Agent, LLM
from .tools.yahoo_finance import YahooFinanceTools
from .tools.web_search import WebSearchTools
from .tools.sec_api import SECTools
from .tools.sp500_analysis import SP500Tools
from .tools.technical_analysis import TechnicalAnalysisTools

logger = logging.getLogger(__name__)

# Lista de modelos de Groq en orden de preferencia (fallback)
# Ver modelos disponibles: https://console.groq.com/docs/models
# Nota: llama-3.1-8b-instant es más estable para tool calling que llama-3.3-70b
GROQ_MODELS = [
    "groq/llama-3.1-8b-instant",      # Principal: más estable con tools (250K TPM)
    "groq/llama-3.3-70b-versatile",   # Fallback 1: más potente (300K TPM)
    "groq/openai/gpt-oss-20b",        # Fallback 2: alternativa (250K TPM)
]

# Configuración de reintentos
MAX_RETRIES = 2
RETRY_DELAY_SECONDS = 16  # Groq sugiere ~15s en el error


def create_llm_with_fallback(model_index: int = 0) -> LLM:
    """
    Crea una instancia de LLM con el modelo especificado.
    Usa la lista GROQ_MODELS para seleccionar el modelo por índice.
    """
    model = os.getenv("LLM_MODEL") if model_index == 0 else None
    if not model or model_index > 0:
        model = GROQ_MODELS[min(model_index, len(GROQ_MODELS) - 1)]

    logger.info(f"Usando modelo LLM: {model}")
    return LLM(
        model=model,
        api_key=os.getenv("GROQ_API_KEY"),
        # IMPORTANTE: Groq requiere tool_choice="auto" para usar herramientas correctamente
        # Sin esto, da error "Tool choice is none, but model called a tool"
        tool_choice="auto"
    )


class LLMManager:
    """
    Gestor de LLM con soporte para fallback automático entre modelos.
    Si un modelo alcanza el rate limit, intenta con el siguiente.
    """

    def __init__(self):
        self._current_model_index = 0
        self._llm = create_llm_with_fallback(self._current_model_index)
        self._last_rate_limit_time = 0

    @property
    def llm(self) -> LLM:
        return self._llm

    def switch_to_next_model(self) -> bool:
        """
        Cambia al siguiente modelo en la lista de fallback.
        Retorna True si se pudo cambiar, False si no hay más modelos.
        """
        if self._current_model_index < len(GROQ_MODELS) - 1:
            self._current_model_index += 1
            self._llm = create_llm_with_fallback(self._current_model_index)
            logger.warning(
                f"Rate limit alcanzado. Cambiando a modelo de fallback: "
                f"{GROQ_MODELS[self._current_model_index]}"
            )
            return True
        return False

    def reset_to_primary(self):
        """Resetea al modelo principal."""
        self._current_model_index = 0
        self._llm = create_llm_with_fallback(0)

    def handle_rate_limit(self):
        """
        Maneja un error de rate limit.
        Primero intenta esperar, luego cambia de modelo si es necesario.
        """
        current_time = time.time()

        # Si el último rate limit fue hace más de 60 segundos, intentamos esperar
        if current_time - self._last_rate_limit_time > 60:
            self._last_rate_limit_time = current_time
            logger.warning(f"Rate limit alcanzado. Esperando {RETRY_DELAY_SECONDS}s...")
            time.sleep(RETRY_DELAY_SECONDS)
            return

        # Si ya esperamos recientemente, cambiamos de modelo
        if not self.switch_to_next_model():
            # No hay más modelos, esperamos como último recurso
            logger.warning("No hay más modelos de fallback. Esperando antes de reintentar...")
            time.sleep(RETRY_DELAY_SECONDS * 2)


# Instancia global del gestor de LLM
llm_manager = LLMManager()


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
                SECTools.get_sec_filings,
                SP500Tools.get_sp500_overview,
                SP500Tools.get_sp500_performance
            ],
            llm=llm_manager.llm,  # Usa el LLM actual del manager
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
                YahooFinanceTools.get_analyst_recommendations,
                TechnicalAnalysisTools.calculate_moving_averages,
                TechnicalAnalysisTools.calculate_volatility,
                TechnicalAnalysisTools.calculate_support_resistance
            ],
            llm=llm_manager.llm,  # Usa el LLM actual del manager
            verbose=True,
            allow_delegation=False
        )

    def investment_strategist(self) -> Agent:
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
                TechnicalAnalysisTools.calculate_support_resistance
            ],
            llm=llm_manager.llm,  # Usa el LLM actual del manager
            verbose=True,
            allow_delegation=False
        )
