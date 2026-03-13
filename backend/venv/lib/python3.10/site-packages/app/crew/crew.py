from crewai import Crew, Process
from .agents import InvestmentAgents
from .tasks import InvestmentTasks

class InvestmentCrew:
    def __init__(self, ticker: str, user_question: str):
        self.ticker = ticker
        self.user_question = user_question
        self.agents = InvestmentAgents()
        self.tasks = InvestmentTasks()

    def run(self):
        # Inicializar agentes
        market_researcher = self.agents.market_researcher()
        financial_analyst = self.agents.financial_analyst()
        investment_strategist = self.agents.investment_strategist()

        # Inicializar tareas
        research = self.tasks.research_task(market_researcher, self.ticker)
        analysis = self.tasks.analysis_task(financial_analyst, self.ticker)
        strategy = self.tasks.strategy_task(investment_strategist, self.ticker, self.user_question)

        # Crear el Crew
        crew = Crew(
            agents=[market_researcher, financial_analyst, investment_strategist],
            tasks=[research, analysis, strategy],
            process=Process.sequential,
            verbose=True
        )

        return crew.kickoff()
