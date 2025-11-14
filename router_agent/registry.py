"""
Sistema de Registro de Agentes A2A

Este módulo implementa el descubrimiento dinámico y gestión de agentes A2A.
Descubre capacidades de agentes mediante el endpoint /.well-known/agent.json
"""

import httpx
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import AgentCard

logger = logging.getLogger(__name__)

@dataclass
class RegisteredAgent:
    """
    Representa un agente registrado con sus capacidades y cliente.
    """
    name: str
    url: str
    agent_card: AgentCard
    client: A2AClient
    skills: List[str]
    description: str


class AgentRegistry:
    """
    Registro centralizado de agentes A2A con descubrimiento dinámico.
    
    Características:
    - Descubrimiento automático via /.well-known/agent.json
    - Verificación de disponibilidad de agentes
    - Gestión de múltiples conexiones
    - Cache de capacidades de agentes
    """
    
    def __init__(self):
        self.agents: Dict[str, RegisteredAgent] = {}
        self.httpx_client = httpx.AsyncClient(timeout=30.0)
        logger.info("🔧 Agent Registry initialized")
    
    async def discover_and_register(self, agent_url: str, agent_id: str) -> bool:
        """
        Descubre y registra un agente A2A mediante su URL.
        
        Proceso:
        1. Conecta al endpoint /.well-known/agent.json
        2. Obtiene la AgentCard con capacidades
        3. Crea un cliente A2A para comunicación
        4. Registra el agente en el sistema
        
        Args:
            agent_url: URL base del agente (ej. http://localhost:2001)
            agent_id: Identificador único para el agente
            
        Returns:
            True si el registro fue exitoso, False en caso contrario
        """
        try:
            logger.info(f"🔍 Discovering agent at {agent_url}...")
            
            # PASO 1: Descubrir capacidades mediante AgentCard
            resolver = A2ACardResolver(
                httpx_client=self.httpx_client,
                base_url=agent_url
            )
            agent_card = await resolver.get_agent_card()
            
            logger.info(f"✅ Discovered: {agent_card.name}")
            logger.info(f"   Description: {agent_card.description}")
            logger.info(f"   Skills: {len(agent_card.skills)} available")
            
            # PASO 2: Crear cliente A2A para comunicación
            a2a_client = A2AClient(
                httpx_client=self.httpx_client,
                agent_card=agent_card
            )
            
            # PASO 3: Extraer información de habilidades
            skills = []
            for skill in agent_card.skills:
                skills.extend(skill.tags)
                logger.info(f"   - {skill.name}: {skill.description}")
            
            # PASO 4: Registrar agente
            registered_agent = RegisteredAgent(
                name=agent_card.name,
                url=agent_url,
                agent_card=agent_card,
                client=a2a_client,
                skills=skills,
                description=agent_card.description
            )
            
            self.agents[agent_id] = registered_agent
            logger.info(f"✅ Agent '{agent_id}' registered successfully")
            
            return True
            
        except httpx.ConnectError:
            logger.error(f"❌ Cannot connect to agent at {agent_url} - is it running?")
            return False
        except Exception as e:
            logger.error(f"❌ Failed to register agent at {agent_url}: {e}")
            return False
    
    def get_agent(self, agent_id: str) -> Optional[RegisteredAgent]:
        """
        Obtiene un agente registrado por su ID.
        
        Args:
            agent_id: Identificador del agente
            
        Returns:
            RegisteredAgent o None si no existe
        """
        return self.agents.get(agent_id)
    
    def get_all_agents(self) -> Dict[str, RegisteredAgent]:
        """Retorna todos los agentes registrados."""
        return self.agents
    
    def get_agent_capabilities(self) -> Dict[str, Dict]:
        """
        Retorna las capacidades de todos los agentes registrados.
        
        Returns:
            Diccionario con información de capacidades por agente
        """
        capabilities = {}
        for agent_id, agent in self.agents.items():
            capabilities[agent_id] = {
                'name': agent.name,
                'description': agent.description,
                'skills': agent.skills,
                'url': agent.url,
                'streaming': agent.agent_card.capabilities.streaming if agent.agent_card.capabilities else False
            }
        return capabilities
    
    def is_agent_available(self, agent_id: str) -> bool:
        """
        Verifica si un agente está disponible en el registro.
        
        Args:
            agent_id: Identificador del agente
            
        Returns:
            True si el agente está registrado y disponible
        """
        return agent_id in self.agents
    
    async def close(self):
        """Cierra todas las conexiones HTTP."""
        await self.httpx_client.aclose()
        logger.info("🔌 Agent Registry closed")
    
    def __str__(self):
        """Representación en string del registro."""
        if not self.agents:
            return "AgentRegistry: No agents registered"
        
        lines = [f"AgentRegistry: {len(self.agents)} agent(s) registered"]
        for agent_id, agent in self.agents.items():
            lines.append(f"  - {agent_id}: {agent.name} ({agent.url})")
        return "\n".join(lines)

