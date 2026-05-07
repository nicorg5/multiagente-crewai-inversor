"""
API routes for investment analysis.

This module provides FastAPI endpoints for running investment analysis
using the multi-agent crew.
"""

from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from ..crew import InvestmentCrew
from ..main import get_llm_provider

router = APIRouter()


class AnalysisRequest(BaseModel):
    """Request model for stock analysis."""

    ticker: Optional[str] = None
    question: str


@router.post("/analyze")
async def analyze_stock(request: AnalysisRequest):
    """
    Run investment analysis for a stock or general question.

    Args:
        request (AnalysisRequest): The analysis request with ticker and question.

    Returns:
        dict: Analysis result with status and crew output.

    Raises:
        HTTPException: If analysis fails.
    """
    try:
        llm_provider = get_llm_provider()
        crew = InvestmentCrew(
            llm_provider=llm_provider,
            ticker=request.ticker,
            user_question=request.question,
        )
        result = crew.run()
        return {"status": "success", "result": str(result)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/health")
async def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Status information.
    """
    return {"status": "ok"}
