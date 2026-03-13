from crewai import Task
from .agents import InvestmentAgents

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
