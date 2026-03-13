import yfinance as yf
from crewai.tools import tool

class YahooFinanceTools:
    
    @tool("get_stock_info")
    def get_stock_info(ticker: str):
        """
        Obtiene información general de una acción (sector, industria, descripción, etc.).
        """
        stock = yf.Ticker(ticker)
        return stock.info

    @tool("get_stock_history")
    def get_stock_history(ticker: str, period: str = "1mo"):
        """
        Obtiene el histórico de precios de una acción para un periodo determinado (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max).
        """
        stock = yf.Ticker(ticker)
        return stock.history(period=period).to_string()

    @tool("get_financial_statements")
    def get_financial_statements(ticker: str):
        """
        Obtiene los estados financieros (balance, flujo de caja, perdidas y ganancias) de una empresa.
        """
        stock = yf.Ticker(ticker)
        financials = {
            "balance_sheet": stock.balance_sheet.to_string(),
            "cashflow": stock.cashflow.to_string(),
            "income_stmt": stock.income_stmt.to_string()
        }
        return financials

    @tool("get_analyst_recommendations")
    def get_analyst_recommendations(ticker: str):
        """
        Obtiene las recomendaciones recientes de analistas para una acción.
        """
        stock = yf.Ticker(ticker)
        return stock.recommendations.to_string()
