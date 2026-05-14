import yfinance as yf
import pandas as pd
from crewai.tools import tool

class TechnicalAnalysisTools:

    @tool("calculate_moving_averages")
    def calculate_moving_averages(ticker: str, period: str = "3mo"):
        """
        Calcula las medias móviles simples (SMA) de 20 y 50 días para un activo.
        Útil para identificar tendencias a corto y mediano plazo.
        """
        try:
            stock = yf.Ticker(ticker)
            history = stock.history(period=period)

            history['SMA_20'] = history['Close'].rolling(window=20).mean()
            history['SMA_50'] = history['Close'].rolling(window=50).mean()

            latest = history.tail(1)
            return {
                "ticker": ticker,
                "current_price": round(latest['Close'].values[0], 2),
                "sma_20": round(latest['SMA_20'].values[0], 2),
                "sma_50": round(latest['SMA_50'].values[0], 2),
                "price_above_sma20": latest['Close'].values[0] > latest['SMA_20'].values[0],
                "price_above_sma50": latest['Close'].values[0] > latest['SMA_50'].values[0]
            }
        except Exception as e:
            return f"Error calculando medias móviles para {ticker}: {str(e)}"

    @tool("calculate_volatility")
    def calculate_volatility(ticker: str, period: str = "1y"):
        """
        Calcula la volatilidad (desviación estándar de retornos diarios) y el beta de un activo.
        Útil para evaluar el riesgo relativo de una inversión.
        """
        try:
            stock = yf.Ticker(ticker)
            history = stock.history(period=period)

            daily_returns = history['Close'].pct_change()
            volatility = daily_returns.std() * (252 ** 0.5)  # Volatilidad anualizada

            return {
                "ticker": ticker,
                "volatility_annualized": round(volatility * 100, 2),
                "volatility_description": "Alta" if volatility > 0.30 else "Moderada" if volatility > 0.15 else "Baja"
            }
        except Exception as e:
            return f"Error calculando volatilidad para {ticker}: {str(e)}"

    @tool("calculate_support_resistance")
    def calculate_support_resistance(ticker: str, period: str = "6mo"):
        """
        Identifica niveles de soporte (mínimos) y resistencia (máximos) en los últimos períodos.
        Útil para determinar puntos de entrada y salida potenciales.
        """
        try:
            stock = yf.Ticker(ticker)
            history = stock.history(period=period)

            resistance = history['High'].max()
            support = history['Low'].min()
            current_price = history['Close'].iloc[-1]

            return {
                "ticker": ticker,
                "current_price": round(current_price, 2),
                "resistance": round(resistance, 2),
                "support": round(support, 2),
                "distance_to_resistance": round((resistance - current_price) / current_price * 100, 2),
                "distance_to_support": round((current_price - support) / current_price * 100, 2)
            }
        except Exception as e:
            return f"Error calculando soporte y resistencia para {ticker}: {str(e)}"
