from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..crew import InvestmentCrew

router = APIRouter()

class AnalysisRequest(BaseModel):
    ticker: Optional[str] = None
    question: str

@router.post("/analyze")
async def analyze_stock(request: AnalysisRequest):
    try:
        crew = InvestmentCrew(request.ticker, request.question)
        result = crew.run()
        return {"status": "success", "result": str(result)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    return {"status": "ok"}
