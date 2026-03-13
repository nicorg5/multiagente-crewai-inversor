import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .api.routes import router as api_router
from .services.langfuse_client import init_langfuse

# Cargar variables de entorno
load_dotenv()

# Inicializar Observabilidad
init_langfuse()

app = FastAPI(title="Sistema Multiagente de Inversiones")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Bienvenido al Sistema Multiagente de Inversiones API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
