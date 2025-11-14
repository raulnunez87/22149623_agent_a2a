from dotenv import load_dotenv
import os
import sys
import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from agent_config import create_public_agent_card
from agent_executor import SprintPlannerExecutor

def main(host='0.0.0.0', port=2002):
    """
    Punto de entrada del Sprint Planner Agent.
    
    Este agente escucha en el puerto 2002 y expone su AgentCard
    en /.well-known/agent.json para descubrimiento por otros agentes.
    """
    # Cargar variables de entorno
    load_dotenv()
    
    # Validar clave API de OpenAI
    if not os.getenv('OPENAI_API_KEY'):
        print("🚨 Error: OPENAI_API_KEY not found in environment!")
        print("Please create a .env file with your OpenAI API key.")
        sys.exit(1)
    
    print("✅ OpenAI API Key found - initializing Sprint Planner Agent")
    
    # Inicializar componentes del servidor A2A
    agent_card = create_public_agent_card(host, port)
    request_handler = DefaultRequestHandler(
        agent_executor=SprintPlannerExecutor(),
        task_store=InMemoryTaskStore(),
    )
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler
    )
    
    print(f"🚀 Sprint Planner Agent starting on {host}:{port}")
    print(f"📋 Agent Card available at: http://{host}:{port}/.well-known/agent.json")
    
    uvicorn.run(server.build(), host=host, port=port)

if __name__ == '__main__':
    # Permitir configuración del puerto via variable de entorno
    port = int(os.getenv('SPRINT_PLANNER_PORT', 2002))
    main(port=port)

