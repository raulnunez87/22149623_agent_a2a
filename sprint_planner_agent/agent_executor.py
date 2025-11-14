import logging
from typing import Optional

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import (
    InternalError,
    InvalidParamsError,
    Part,
    Task,
    TaskState,
    TextPart,
    UnsupportedOperationError,
)
from a2a.utils import new_agent_text_message, new_task
from a2a.utils.errors import ServerError

from agent import SprintPlannerAgent

logger = logging.getLogger(__name__)

class SprintPlannerExecutor(AgentExecutor):
    """
    Ejecuta solicitudes de planificación de sprints usando el SprintPlannerAgent.
    
    Gestiona la integración del protocolo A2A, respuestas en streaming,
    y administración de tareas para la planificación de sprints.
    """

    def __init__(self):
        self.agent = SprintPlannerAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """
        Ejecuta una solicitud de planificación de sprint con actualizaciones en tiempo real.
        
        Args:
            context: Contexto de la solicitud con la consulta del usuario
            event_queue: Cola para enviar actualizaciones al cliente
            
        Raises:
            ServerError: Si la validación falla o la ejecución encuentra errores
        """
        # Validar la solicitud
        self._validate_request_or_raise(context)
        
        # Configurar tarea y componentes
        query = context.get_user_input()
        task = await self._get_or_create_task(context, event_queue)
        updater = TaskUpdater(event_queue, context.task_id, context.context_id)
        
        # Extraer thread ID
        thread_id = self._extract_thread_id(context)
        
        logger.info(f"🔍 Sprint Planner: thread_id = {thread_id}")
        logger.info(f"📝 Sprint Planner: query = '{query}'")
        
        # Procesar la consulta con streaming
        await self._process_agent_stream(query, thread_id, task, updater)

    def _extract_thread_id(self, context: RequestContext) -> str:
        """Extrae thread_id desde metadata o usa fallback."""
        try:
            metadata = getattr(context.message, 'metadata', None)
            if metadata and isinstance(metadata, dict):
                thread_id = metadata.get('thread_id')
                if thread_id:
                    logger.info(f"📋 Using thread_id from metadata: {thread_id}")
                    return thread_id
        except Exception as e:
            logger.warning(f"Failed to extract thread_id from metadata: {e}")
        
        fallback_id = "sprint_planning_conversation"
        logger.info(f"📋 Using fallback thread_id: {fallback_id}")
        return fallback_id

    def _validate_request_or_raise(self, context: RequestContext) -> None:
        """Valida la solicitud y lanza error si es inválida."""
        if self._has_validation_errors(context):
            raise ServerError(error=InvalidParamsError())

    def _has_validation_errors(self, context: RequestContext) -> bool:
        """Verifica si el contexto tiene errores de validación."""
        return False

    async def _get_or_create_task(self, context: RequestContext, event_queue: EventQueue) -> Task:
        """Obtiene la tarea existente o crea una nueva."""
        task = context.current_task
        if not task:
            task = new_task(context.message)
            await event_queue.enqueue_event(task)
        return task

    async def _process_agent_stream(self, query: str, thread_id: str, task: Task, updater: TaskUpdater) -> None:
        """
        Procesa la respuesta en streaming del agente.
        
        Args:
            query: Consulta del usuario
            thread_id: ID del hilo de conversación
            task: Tarea actual siendo procesada
            updater: TaskUpdater para enviar actualizaciones
        """
        try:
            async for response in self.agent.stream(query, thread_id):
                await self._handle_agent_response(response, task, updater)
                
        except Exception as e:
            logger.error(f"Agent execution failed for task {task.id}: {e}")
            raise ServerError(error=InternalError()) from e

    async def _handle_agent_response(
        self, 
        response: dict, 
        task: Task, 
        updater: TaskUpdater
    ) -> None:
        """Maneja una respuesta del stream del agente."""
        is_complete = response['is_task_complete']
        needs_input = response['require_user_input'] 
        content = response['content']

        if self._is_progress_update(is_complete, needs_input):
            await self._send_progress_update(updater, content, task)
            
        elif needs_input:
            await self._send_input_request(updater, content, task)
            
        else:  # Tarea completada
            await self._send_completion(updater, content)

    def _is_progress_update(self, is_complete: bool, needs_input: bool) -> bool:
        """Verifica si es una actualización de progreso."""
        return not is_complete and not needs_input

    async def _send_progress_update(self, updater: TaskUpdater, content: str, task: Task) -> None:
        """Envía una actualización de progreso al cliente."""
        message = new_agent_text_message(content, task.context_id, task.id)
        await updater.update_status(TaskState.working, message)

    async def _send_input_request(self, updater: TaskUpdater, content: str, task: Task) -> None:
        """Solicita input del usuario y pausa la ejecución."""
        message = new_agent_text_message(content, task.context_id, task.id)
        await updater.update_status(TaskState.input_required, message, final=True)

    async def _send_completion(self, updater: TaskUpdater, content: str) -> None:
        """Envía el resultado final y marca la tarea como completa."""
        artifact = Part(root=TextPart(text=content))
        await updater.add_artifact([artifact], name='sprint_plan')
        await updater.complete()

    async def cancel(self, request: RequestContext, event_queue: EventQueue) -> Optional[Task]:
        """La operación de cancelación no está soportada."""
        raise ServerError(error=UnsupportedOperationError())

