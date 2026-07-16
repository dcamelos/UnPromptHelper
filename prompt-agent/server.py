#prompt-agent/server.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ag_ui_langgraph import LangGraphAgent, add_langgraph_fastapi_endpoint
from agent import graph

app = FastAPI()

# Configuración de seguridad CORS para que React (puerto 3000) pueda consultar
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cambiamos el nombre oficial aquí a 'prompt_agent'
agent = LangGraphAgent(
    name="prompt_agent",
    description="Agente experto en optimizar y refinar prompts de usuario",
    graph=graph,
)

# Registramos el endpoint en la ruta /agent
add_langgraph_fastapi_endpoint(app, agent, path="/agent")

if __name__ == "__main__":
    import uvicorn
    
    # 1. Leemos las variables de entorno inyectadas por Docker (con un fallback local seguro)
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    
    # 2. Arrancamos uvicorn con la configuración dinámica
    uvicorn.run("server:app", host=host, port=port, reload=True)
