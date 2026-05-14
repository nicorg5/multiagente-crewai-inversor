"""
Investment Crew for multi-agent analysis.

This module defines the main crew that orchestrates the investment analysis agents.
The crew is initialized with an LLM provider and uses it to create all agents.
"""

import logging
from typing import Optional
from crewai import Crew, Process

from ..llm.provider import LLMProvider
from .agents import InvestmentAgents
from .tasks import InvestmentTasks

logger = logging.getLogger(__name__)


class InvestmentCrew:
    """
    Orchestrates investment analysis using multiple specialized agents.

    The crew coordinates three agents (researcher, analyst, strategist) to provide
    comprehensive investment analysis. It uses a provided LLMProvider for all agents.

    Example:
        ```python
        from app.llm import LLMProviderFactory
        from app.crew import InvestmentCrew

        provider = LLMProviderFactory.create_provider()
        crew = InvestmentCrew(
            llm_provider=provider,
            ticker="AAPL",
            user_question="Should I buy Apple stock?"
        )
        result = crew.run()
        ```
    """

    def __init__(self, llm_provider: LLMProvider, ticker: Optional[str], user_question: str):
        """
        Initialize InvestmentCrew.

        Args:
            llm_provider (LLMProvider): The LLM provider for all agents.
            ticker (Optional[str]): Stock ticker (e.g., "AAPL"). If None, uses general question flow.
            user_question (str): The user's question or analysis request.

        Raises:
            ValueError: If llm_provider is None or user_question is empty.
        """
        if not llm_provider:
            raise ValueError("llm_provider must not be None")
        if not user_question:
            raise ValueError("user_question must not be empty")

        self.llm_provider = llm_provider
        self.ticker = ticker
        self.user_question = user_question
        self.agents = InvestmentAgents(llm_provider=llm_provider)
        self.tasks = InvestmentTasks()

        logger.info(
            f"InvestmentCrew initialized: "
            f"ticker={ticker}, question_length={len(user_question)} chars"
        )

    def _create_crew(self) -> Crew:
        """
        Create the CrewAI crew with tasks based on the ticker.

        Returns:
            Crew: Configured crew ready to run.
        """
        market_researcher = self.agents.market_researcher()
        financial_analyst = self.agents.financial_analyst()
        investment_strategist = self.agents.investment_strategist()

        if self.ticker:
            # Stock-specific analysis flow
            research = self.tasks.research_task(market_researcher, self.ticker)
            analysis = self.tasks.analysis_task(financial_analyst, self.ticker)
            strategy = self.tasks.strategy_task(
                investment_strategist, self.ticker, self.user_question
            )

            return Crew(
                agents=[market_researcher, financial_analyst, investment_strategist],
                tasks=[research, analysis, strategy],
                process=Process.sequential,
                verbose=True,
            )
        else:
            # General question flow (no specific stock)
            general_task = self.tasks.general_question_task(
                investment_strategist, self.user_question
            )

            return Crew(
                agents=[investment_strategist],
                tasks=[general_task],
                process=Process.sequential,
                verbose=True,
            )

    def run(self):
        """
        Execute the investment analysis crew.

        Returns:
            The crew's analysis result.

        Raises:
            Exception: If the crew execution fails.
        """
        try:
            crew = self._create_crew()
            logger.info(
                f"Running crew: ticker={self.ticker}, "
                f"provider={self.llm_provider.get_config().get('provider', 'unknown')}"
            )
            result = crew.kickoff()
            logger.info("Crew execution completed successfully")
            return result

        except Exception as e:
            logger.error(f"Crew execution failed: {str(e)}")
            raise
