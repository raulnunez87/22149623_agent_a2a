from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import AIMessage, ToolMessage
from typing import AsyncGenerator, Dict

# Almacén de memoria global
memory = MemorySaver()

class SprintPlannerAgent:
    """
    Agente especializado en planificación de sprints ágiles usando LangGraph.
    
    Capacidades:
    - Planificación de sprints con estimaciones
    - Creación de historias de usuario
    - Distribución de tareas por prioridad
    - Gestión de backlog y roadmaps
    - Memoria conversacional para seguimiento continuo
    """
    
    SYSTEM_INSTRUCTION = (
        'You are an expert Agile Sprint Planning assistant. '
        'Your specialization is helping teams plan and organize their sprints effectively. '
        'You can:\n'
        '1. Create sprint plans with user stories and tasks\n'
        '2. Estimate story points and effort\n'
        '3. Prioritize backlog items\n'
        '4. Distribute work across team members\n'
        '5. Identify dependencies and blockers\n'
        '6. Suggest sprint goals and success criteria\n'
        '7. Create roadmaps and release plans\n'
        'You should follow Agile and Scrum best practices. '
        'If requirements are unclear, ask for clarification about team size, sprint duration, or project context. '
        'Set response status to input_required if you need more information. '
        'Set response status to completed when the sprint plan is ready.'
    )
    
    def __init__(self):
        self.model = ChatOpenAI(model='gpt-4o-mini', temperature=0.4)
        
        # Crear agente React con checkpoint de memoria
        self.graph = create_react_agent(
            self.model,
            tools=[],  # No external tools needed for sprint planning
            checkpointer=memory,
            prompt=self.SYSTEM_INSTRUCTION,
        )
    
    async def stream(self, query: str, thread_id: str) -> AsyncGenerator[Dict, None]:
        """
        Procesa una solicitud de planificación de sprint con streaming.
        
        Args:
            query: Solicitud del usuario
            thread_id: ID del hilo de conversación
            
        Yields:
            Actualizaciones de progreso y respuesta final
        """
        inputs = {'messages': [('user', query)]}
        config = {'configurable': {'thread_id': thread_id}}
        
        # Transmitir cada paso del razonamiento
        for step in self.graph.stream(inputs, config, stream_mode='values'):
            progress_update = self._handle_agent_step(step)
            if progress_update:
                yield progress_update
        
        # Respuesta final
        yield self.get_agent_response(config)
    
    def _handle_agent_step(self, step):
        """Procesa pasos intermedios del agente."""
        latest_message = step['messages'][-1]
        
        if isinstance(latest_message, AIMessage):
            if latest_message.content:
                content = latest_message.content.strip()
                if content:
                    # Solo mostrar resumen del razonamiento
                    if len(content) > 200:
                        content = content[:200] + "..."
                    return {
                        'is_task_complete': False,
                        'require_user_input': False,
                        'content': f'📋 Planning: {content}'
                    }
        
        return None
    
    def get_agent_response(self, config):
        """Obtiene la respuesta final del agente."""
        state = self.graph.get_state(config)
        if state.values and 'messages' in state.values:
            messages = state.values['messages']
            if messages:
                last_message = messages[-1]
                if hasattr(last_message, 'content'):
                    return {
                        'is_task_complete': True,
                        'require_user_input': False,
                        'content': last_message.content
                    }
        
        return {
            'is_task_complete': True,
            'require_user_input': False,
            'content': 'Sprint plan created successfully.'
        }

