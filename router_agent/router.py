"""
Router Agent con LangGraph

Este módulo implementa un agente de enrutamiento inteligente que usa LangGraph
y un LLM para decidir qué agente especializado debe manejar cada consulta.
"""

from typing import Dict, TypedDict, List
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)


class RoutingDecision(BaseModel):
    """
    Modelo estructurado para decisiones de enrutamiento.
    """
    agent_id: str = Field(description="ID del agente seleccionado: 'code_generator', 'sprint_planner', o 'none'")
    reasoning: str = Field(description="Explicación de por qué se seleccionó este agente")
    confidence: float = Field(description="Nivel de confianza en la decisión (0-1)")


class RouterState(TypedDict):
    """
    Estado del grafo de enrutamiento.
    """
    query: str
    available_agents: Dict
    routing_decision: RoutingDecision
    analysis: str


class RouterAgent:
    """
    Agente de enrutamiento basado en LangGraph que analiza consultas
    y decide inteligentemente qué agente especializado debe procesarlas.
    
    Arquitectura:
    - Usa LangGraph para crear un flujo de decisión estructurado
    - Emplea un LLM para analizar la intención de la consulta
    - Considera las capacidades de los agentes disponibles
    - Retorna decisiones estructuradas con razonamiento
    """
    
    def __init__(self, agent_capabilities: Dict):
        """
        Inicializa el Router Agent.
        
        Args:
            agent_capabilities: Diccionario con las capacidades de cada agente
        """
        self.agent_capabilities = agent_capabilities
        self.model = ChatOpenAI(model='gpt-4o-mini', temperature=0.2)
        
        # Crear el grafo de enrutamiento con LangGraph
        self.graph = self._build_routing_graph()
        
        logger.info("🧠 Router Agent initialized with LangGraph")
    
    def _build_routing_graph(self) -> StateGraph:
        """
        Construye el grafo de decisión de enrutamiento con LangGraph.
        
        Flujo:
        1. analyze_query: Analiza la consulta del usuario
        2. make_routing_decision: Decide qué agente debe manejarla
        """
        workflow = StateGraph(RouterState)
        
        # Definir nodos del grafo
        workflow.add_node("analyze_query", self._analyze_query_node)
        workflow.add_node("make_routing_decision", self._make_routing_decision_node)
        
        # Definir flujo
        workflow.set_entry_point("analyze_query")
        workflow.add_edge("analyze_query", "make_routing_decision")
        workflow.add_edge("make_routing_decision", END)
        
        return workflow.compile()
    
    def _analyze_query_node(self, state: RouterState) -> RouterState:
        """
        Nodo 1: Analiza la consulta del usuario para entender su intención.
        """
        query = state['query']
        available_agents = state['available_agents']
        
        # Crear descripción de agentes disponibles
        agents_info = self._format_agents_info(available_agents)
        
        # Prompt para análisis
        analysis_prompt = f"""
Analyze the following user query and determine its main intent:

USER QUERY: "{query}"

AVAILABLE AGENTS:
{agents_info}

Provide a brief analysis of what the user is trying to accomplish.
"""
        
        response = self.model.invoke(analysis_prompt)
        analysis = response.content
        
        logger.info(f"📊 Query analysis: {analysis[:100]}...")
        
        state['analysis'] = analysis
        return state
    
    def _make_routing_decision_node(self, state: RouterState) -> RouterState:
        """
        Nodo 2: Toma la decisión de enrutamiento basada en el análisis.
        """
        query = state['query']
        analysis = state['analysis']
        available_agents = state['available_agents']
        
        # Crear descripción detallada de agentes
        agents_info = self._format_agents_info(available_agents)
        
        # Prompt para decisión de enrutamiento
        decision_prompt = f"""
Based on the analysis, decide which agent should handle this query.

USER QUERY: "{query}"
ANALYSIS: {analysis}

AVAILABLE AGENTS:
{agents_info}

INSTRUCTIONS:
- Choose 'code_generator' if the query is about generating, writing, or creating code
- Choose 'sprint_planner' if the query is about sprint planning, backlog, tasks, user stories, or project management
- Choose 'none' if the query doesn't match any agent's capabilities or is a general question

Return your decision with reasoning and confidence level (0-1).
"""
        
        # Usar structured output para obtener decisión formateada
        structured_model = self.model.with_structured_output(RoutingDecision)
        decision = structured_model.invoke(decision_prompt)
        
        logger.info(f"🎯 Routing decision: {decision.agent_id} (confidence: {decision.confidence})")
        logger.info(f"   Reasoning: {decision.reasoning}")
        
        state['routing_decision'] = decision
        return state
    
    def _format_agents_info(self, available_agents: Dict) -> str:
        """Formatea información de agentes para los prompts."""
        lines = []
        for agent_id, info in available_agents.items():
            lines.append(f"\n{agent_id.upper()}:")
            lines.append(f"  Name: {info['name']}")
            lines.append(f"  Description: {info['description']}")
            lines.append(f"  Skills: {', '.join(info['skills'])}")
        return '\n'.join(lines)
    
    async def route_query(self, query: str) -> RoutingDecision:
        """
        Enruta una consulta al agente apropiado usando LangGraph.
        
        Args:
            query: Consulta del usuario
            
        Returns:
            RoutingDecision con el agente seleccionado y razonamiento
        """
        logger.info(f"🔀 Routing query: {query[:100]}...")
        
        # Estado inicial
        initial_state = {
            'query': query,
            'available_agents': self.agent_capabilities,
            'routing_decision': None,
            'analysis': ''
        }
        
        # Ejecutar el grafo de enrutamiento
        final_state = self.graph.invoke(initial_state)
        
        return final_state['routing_decision']
    
    def get_available_agents(self) -> List[str]:
        """Retorna lista de IDs de agentes disponibles."""
        return list(self.agent_capabilities.keys())

