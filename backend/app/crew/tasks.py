"""
Investment analysis tasks.

These tasks are designed to work with InvestmentAgents that have already been
initialized with an LLM provider. The agents passed to these tasks already have
the LLM configured (via dependency injection), so no additional LLM configuration
is needed here.

Tasks are organized in a sequential flow:
1. research_task: Gather market data and news
2. analysis_task: Analyze financial data
3. strategy_task: Generate investment recommendations
4. general_question_task: Answer general market questions
"""

from crewai import Task


class InvestmentTasks:
    def research_task(self, agent, ticker: str):
        return Task(
            description=f"Investiga a fondo la empresa con el ticker {ticker}. Recopila noticias recientes, información general de la empresa y resúmenes de los últimos informes presentados.",
            expected_output="Un informe detallado con las últimas noticias, resumen de la empresa y puntos clave de los informes de la SEC.",
            agent=agent
        )

    def analysis_task(self, agent, ticker: str):
        return Task(
            description=f"Basado en la investigación, analiza los estados financieros de {ticker}. Evalúa ratios de valoración, rentabilidad y salud financiera.",
            expected_output="Un análisis financiero exhaustivo que destaque fortalezas, debilidades y tendencias financieras.",
            agent=agent
        )

    def strategy_task(self, agent, ticker: str, user_question: str):
        return Task(
            description=f"Utiliza toda la información recopilada para responder a la pregunta del usuario: '{user_question}'. Proporciona una recomendación final de inversión para {ticker}.",
            expected_output="Una recomendación de inversión clara y justificada (Comprar, Mantener o Vender), respondiendo directamente a la consulta del usuario.",
            agent=agent
        )

    def general_question_task(self, agent, user_question: str):
        return Task(
            description=f"""Responde a la siguiente pregunta del usuario: '{user_question}'

IMPORTANTE:
- Si la pregunta menciona una acción específica (ej: Amazon, Apple, Tesla, AMZN, AAPL, TSLA), DEBES usar la herramienta get_stock_info con el ticker correspondiente para obtener el precio actual.
- Si necesitas información actualizada del mercado, usa search_news o search_general.
- NUNCA respondas sin antes usar al menos una herramienta para obtener datos reales.
- Si no encuentras información con una herramienta, intenta con otra.

Tickers comunes: AMZN (Amazon), AAPL (Apple), TSLA (Tesla), GOOGL (Google), MSFT (Microsoft), META (Meta/Facebook), NVDA (Nvidia)""",
            expected_output="Una respuesta con DATOS REALES obtenidos de las herramientas, incluyendo precios actuales si se preguntó por una acción específica.",
            agent=agent
        )
