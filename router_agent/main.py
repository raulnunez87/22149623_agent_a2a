"""
Router Agent - Main Entry Point

Este módulo integra el Router Agent con el sistema de registro
para crear un sistema completo de enrutamiento de agentes A2A.
"""

import asyncio
import logging
from dotenv import load_dotenv
import os
import sys
from uuid import uuid4

from registry import AgentRegistry
from router import RouterAgent
from a2a.types import MessageSendParams, SendMessageRequest

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RouterAgentSystem:
    """
    Sistema completo de Router Agent con registro de agentes A2A.
    
    Integra:
    - AgentRegistry: Descubrimiento y gestión de agentes
    - RouterAgent: Enrutamiento inteligente con LangGraph
    - A2A Communication: Comunicación con agentes especializados
    """
    
    def __init__(self):
        self.registry = AgentRegistry()
        self.router = None
    
    async def initialize(self):
        """
        Inicializa el sistema:
        1. Descubre y registra agentes A2A
        2. Crea el Router Agent con las capacidades descubiertas
        """
        logger.info("="*60)
        logger.info("🚀 Initializing Router Agent System")
        logger.info("="*60)
        
        # PASO 1: Configurar URLs de agentes
        code_gen_url = f"http://localhost:{os.getenv('CODE_GENERATOR_PORT', '2001')}"
        sprint_planner_url = f"http://localhost:{os.getenv('SPRINT_PLANNER_PORT', '2002')}"
        
        # PASO 2: Descubrir y registrar agentes
        logger.info("\n📡 Discovering A2A Agents...")
        
        agents_to_register = [
            ('code_generator', code_gen_url),
            ('sprint_planner', sprint_planner_url)
        ]
        
        registered_count = 0
        for agent_id, agent_url in agents_to_register:
            success = await self.registry.discover_and_register(agent_url, agent_id)
            if success:
                registered_count += 1
        
        if registered_count == 0:
            logger.error("\n❌ No agents were registered!")
            logger.error("Make sure the specialized agents are running:")
            logger.error(f"  - Code Generator Agent: {code_gen_url}")
            logger.error(f"  - Sprint Planner Agent: {sprint_planner_url}")
            return False
        
        logger.info(f"\n✅ Successfully registered {registered_count}/{len(agents_to_register)} agents")
        
        # PASO 3: Crear Router Agent con capacidades descubiertas
        logger.info("\n🧠 Creating Router Agent with LangGraph...")
        capabilities = self.registry.get_agent_capabilities()
        self.router = RouterAgent(capabilities)
        
        logger.info("\n" + "="*60)
        logger.info("✅ Router Agent System Ready!")
        logger.info("="*60)
        
        return True
    
    async def process_query(self, query: str, verbose: bool = True):
        """
        Procesa una consulta del usuario:
        1. Usa RouterAgent para decidir el agente apropiado
        2. Enruta la consulta al agente especializado
        3. Retorna la respuesta
        
        Args:
            query: Consulta del usuario
            verbose: Si mostrar información detallada
            
        Returns:
            Respuesta del agente especializado
        """
        if verbose:
            logger.info("\n" + "="*60)
            logger.info(f"📥 NEW QUERY: {query}")
            logger.info("="*60)
        
        # PASO 1: Router decide qué agente debe manejar la consulta
        if verbose:
            logger.info("\n🤔 Router Agent analyzing query...")
        
        routing_decision = await self.router.route_query(query)
        
        if verbose:
            logger.info(f"\n🎯 ROUTING DECISION:")
            logger.info(f"   Agent: {routing_decision.agent_id}")
            logger.info(f"   Confidence: {routing_decision.confidence:.2f}")
            logger.info(f"   Reasoning: {routing_decision.reasoning}")
        
        # PASO 2: Verificar si hay un agente disponible
        if routing_decision.agent_id == 'none':
            return {
                'status': 'no_agent_match',
                'message': 'No specialized agent available for this query',
                'reasoning': routing_decision.reasoning
            }
        
        # PASO 3: Obtener el agente del registro
        agent = self.registry.get_agent(routing_decision.agent_id)
        if not agent:
            logger.error(f"❌ Agent '{routing_decision.agent_id}' not found in registry")
            return {
                'status': 'agent_not_found',
                'message': f"Agent {routing_decision.agent_id} is not available"
            }
        
        # PASO 4: Enviar consulta al agente especializado
        if verbose:
            logger.info(f"\n📤 Sending query to {agent.name}...")
        
        try:
            # Crear request A2A
            request = SendMessageRequest(
                id=str(uuid4()),
                params=MessageSendParams(**{
                    'message': {
                        'role': 'user',
                        'parts': [{
                            'kind': 'text',
                            'text': query
                        }],
                        'messageId': uuid4().hex,
                    }
                })
            )
            
            # Enviar al agente y obtener respuesta
            response = await agent.client.send_message(request)
            
            if verbose:
                logger.info(f"✅ Response received from {agent.name}")
            
            return {
                'status': 'success',
                'agent': agent.name,
                'agent_id': routing_decision.agent_id,
                'response': response,
                'routing_reasoning': routing_decision.reasoning
            }
            
        except Exception as e:
            logger.error(f"❌ Error communicating with agent: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    async def close(self):
        """Cierra todas las conexiones."""
        await self.registry.close()
        logger.info("🔌 Router Agent System closed")


async def interactive_demo():
    """
    Demostración interactiva del Router Agent System.
    """
    system = RouterAgentSystem()
    
    try:
        # Inicializar sistema
        success = await system.initialize()
        if not success:
            return
        
        # Consultas de ejemplo
        example_queries = [
            "Generate a Python function to calculate the Fibonacci sequence",
            "Plan a 2-week sprint for developing a REST API",
            "What's the weather like today?",  # No matching agent
            "Create a React component for a login form",
            "Help me prioritize my backlog for the next quarter"
        ]
        
        print("\n" + "="*60)
        print("🎬 ROUTER AGENT DEMO")
        print("="*60)
        
        for i, query in enumerate(example_queries, 1):
            print(f"\n{'='*60}")
            print(f"Example {i}/{len(example_queries)}")
            print(f"{'='*60}")
            
            result = await system.process_query(query, verbose=True)
            
            # Mostrar resultado
            if result['status'] == 'success':
                print(f"\n✅ SUCCESS - Handled by {result['agent']}")
            elif result['status'] == 'no_agent_match':
                print(f"\n⚠️  NO MATCH - {result['message']}")
            else:
                print(f"\n❌ ERROR - {result.get('message', 'Unknown error')}")
            
            # Pausa entre consultas
            await asyncio.sleep(2)
        
        print("\n" + "="*60)
        print("✅ Demo completed!")
        print("="*60)
        
    finally:
        await system.close()


def main():
    """Punto de entrada principal."""
    # Cargar variables de entorno
    load_dotenv()
    
    # Validar API key
    if not os.getenv('OPENAI_API_KEY'):
        print("🚨 Error: OPENAI_API_KEY not found in environment!")
        print("Please create a .env file with your OpenAI API key.")
        sys.exit(1)
    
    # Ejecutar demo
    asyncio.run(interactive_demo())


if __name__ == '__main__':
    main()

