import yfinance as yf
from crewai.tools import tool

class SP500Tools:

    @tool("get_sp500_overview")
    def get_sp500_overview():
        """
        Obtiene información general del índice S&P 500 (cotización actual, cambio, rendimiento).
        Útil para entender el estado general del mercado.
        """
        sp500 = yf.Ticker("^GSPC")
        info = sp500.info
        current_price = info.get("currentPrice", "N/A")
        previous_close = info.get("previousClose", "N/A")

        return {
            "current_price": current_price,
            "previous_close": previous_close,
            "currency": info.get("currency", "USD"),
            "market_cap": info.get("marketCap", "N/A")
        }

    @tool("get_sp500_performance")
    def get_sp500_performance(period: str = "1mo"):
        """
        Obtiene el rendimiento histórico del S&P 500 para un período determinado (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max).
        Útil para analizar tendencias del mercado general.
        """
        sp500 = yf.Ticker("^GSPC")
        history = sp500.history(period=period)
        return history.to_string()

    @tool("get_sp500_sectors")
    def get_sp500_sectors():
        """
        Obtiene información de los principales sectores que componen el S&P 500.
        Útil para entender la composición del índice.
        """
        try:
            sp500 = yf.Ticker("^GSPC")
            info = sp500.info
            sectors = {
                "sector_weights": info.get("sectorWeights", {}),
                "top_holdings": info.get("holdings", {})
            }
            return sectors
        except Exception as e:
            return f"Error obteniendo información de sectores: {str(e)}"
