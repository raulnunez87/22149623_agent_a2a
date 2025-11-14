from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import AIMessage, ToolMessage
from typing import AsyncGenerator, Dict

# Almacén de memoria global
memory = MemorySaver()

class CodeGeneratorAgent:
    """
    Agente especializado en generación de código usando LangGraph.
    
    Capacidades:
    - Generación de código en múltiples lenguajes
    - Análisis de requisitos y diseño de soluciones
    - Refactorización y optimización de código
    - Memoria conversacional para contexto continuo
    """
    
    SYSTEM_INSTRUCTION = (
        'You are an expert code generation assistant. '
        'Your specialization is generating high-quality, production-ready code. '
        'You can generate code in multiple programming languages including Python, JavaScript, TypeScript, Java, Go, and more. '
        'You should:\n'
        '1. Understand the requirements clearly before generating code\n'
        '2. Generate clean, well-documented, and maintainable code\n'
        '3. Follow best practices and design patterns\n'
        '4. Include comments and docstrings\n'
        '5. Consider error handling and edge cases\n'
        'If requirements are unclear, ask for clarification. '
        'Set response status to input_required if you need more information. '
        'Set response status to completed when the code generation is done.'
    )
    
    def __init__(self):
        self.model = ChatOpenAI(model='gpt-4o-mini', temperature=0.3)
        
        # Crear agente React con checkpoint de memoria
        self.graph = create_react_agent(
            self.model,
            tools=[],  # No external tools needed for code generation
            checkpointer=memory,
            prompt=self.SYSTEM_INSTRUCTION,
        )
    
    async def stream(self, query: str, thread_id: str) -> AsyncGenerator[Dict, None]:
        """
        Procesa una solicitud de generación de código con streaming.
        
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
                if content and not content.startswith('```'):
                    # Solo mostrar razonamiento, no código completo
                    if len(content) > 200:
                        content = content[:200] + "..."
                    return {
                        'is_task_complete': False,
                        'require_user_input': False,
                        'content': f'💭 Analyzing: {content}'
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
            'content': 'Code generated successfully.'
        }

