import logging
import time
from typing import Optional
from crewai import Crew, Process
from .agents import InvestmentAgents, llm_manager, GROQ_MODELS, RETRY_DELAY_SECONDS
from .tasks import InvestmentTasks

logger = logging.getLogger(__name__)

MAX_FALLBACK_ATTEMPTS = len(GROQ_MODELS) * 2  # Máximo de intentos totales


class InvestmentCrew:
    def __init__(self, ticker: Optional[str], user_question: str):
        self.ticker = ticker
        self.user_question = user_question
        self.agents = InvestmentAgents()
        self.tasks = InvestmentTasks()

    def _create_crew(self):
        """Crea la crew con los agentes actualizados (usa el LLM actual del manager)."""
        # Reinicializar agentes para que usen el LLM actualizado
        self.agents = InvestmentAgents()

        market_researcher = self.agents.market_researcher()
        financial_analyst = self.agents.financial_analyst()
        investment_strategist = self.agents.investment_strategist()

        if self.ticker:
            research = self.tasks.research_task(market_researcher, self.ticker)
            analysis = self.tasks.analysis_task(financial_analyst, self.ticker)
            strategy = self.tasks.strategy_task(investment_strategist, self.ticker, self.user_question)

            return Crew(
                agents=[market_researcher, financial_analyst, investment_strategist],
                tasks=[research, analysis, strategy],
                process=Process.sequential,
                verbose=True
            )
        else:
            general_task = self.tasks.general_question_task(investment_strategist, self.user_question)

            return Crew(
                agents=[investment_strategist],
                tasks=[general_task],
                process=Process.sequential,
                verbose=True
            )

    def _is_rate_limit_error(self, error: Exception) -> bool:
        """Detecta si el error es un rate limit de Groq/LiteLLM."""
        error_str = str(error).lower()
        return any(keyword in error_str for keyword in [
            "rate_limit",
            "ratelimit",
            "rate limit",
            "too many requests",
            "429",
            "tokens per minute",
            "tpm"
        ])

    def run(self):
        """
        Ejecuta la crew con sistema de fallback automático.
        Si hay rate limit, espera y/o cambia de modelo.
        """
        attempts = 0

        while attempts < MAX_FALLBACK_ATTEMPTS:
            try:
                crew = self._create_crew()
                logger.info(f"Ejecutando crew (intento {attempts + 1})...")
                result = crew.kickoff()
                # Éxito: resetear al modelo principal para la próxima ejecución
                llm_manager.reset_to_primary()
                return result

            except Exception as e:
                attempts += 1

                if self._is_rate_limit_error(e):
                    logger.warning(f"Rate limit detectado: {e}")

                    # Intentar cambiar de modelo
                    if llm_manager.switch_to_next_model():
                        logger.info("Reintentando con modelo de fallback...")
                        continue

                    # Si no hay más modelos, esperar antes de reintentar
                    if attempts < MAX_FALLBACK_ATTEMPTS:
                        wait_time = RETRY_DELAY_SECONDS * (attempts + 1)
                        logger.warning(
                            f"Todos los modelos en rate limit. "
                            f"Esperando {wait_time}s antes de reintentar..."
                        )
                        time.sleep(wait_time)
                        llm_manager.reset_to_primary()
                        continue

                # Si no es rate limit o se agotaron los intentos, propagar el error
                logger.error(f"Error no recuperable después de {attempts} intentos: {e}")
                raise

        raise RuntimeError(
            f"Se agotaron todos los intentos ({MAX_FALLBACK_ATTEMPTS}) "
            f"de ejecutar la crew debido a rate limits"
        )
