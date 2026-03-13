import os
from openinference.instrumentation.crewai import CrewAIInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

def init_langfuse():
    # LangFuse Host (e.g., http://localhost:3000)
    langfuse_host = os.getenv("LANGFUSE_HOST", "http://localhost:3000")
    
    # En un entorno real, usaríamos el endpoint de OTLP de LangFuse
    # Por ahora, esta es la base para la instrumentación
    trace.set_tracer_provider(TracerProvider())
    
    # CrewAI Instrumentor
    CrewAIInstrumentor().instrument()
    
    print("LangFuse (via OpenInference) instrumentado.")

# Para integraciones directas con LangFuse SDK si fuera necesario
# from langfuse import Langfuse
# langfuse_client = Langfuse()
