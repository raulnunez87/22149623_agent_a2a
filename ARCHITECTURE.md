# Arquitectura del Sistema Router Agent

## Visión General

Este documento describe en detalle la arquitectura del sistema Router Agent, explicando cómo los componentes interactúan para crear un sistema de enrutamiento inteligente de agentes A2A.

## Componentes Principales

### 1. Router Agent (LangGraph)

El Router Agent es el cerebro del sistema, utilizando LangGraph para crear un flujo de decisión estructurado.

#### Grafo de Decisión

```
┌─────────────┐
│   START     │
└──────┬──────┘
       │
       v
┌─────────────────────┐
│  Analyze Query Node │
│                     │
│ Input:              │
│ - User query        │
│ - Agent capabilities│
│                     │
│ Output:             │
│ - Query analysis    │
└──────┬──────────────┘
       │
       v
┌──────────────────────────┐
│ Make Routing Decision    │
│                          │
│ Input:                   │
│ - Query analysis         │
│ - Agent capabilities     │
│                          │
│ Process:                 │
│ - LLM with structured    │
│   output                 │
│ - Confidence scoring     │
│                          │
│ Output:                  │
│ - RoutingDecision:       │
│   * agent_id             │
│   * reasoning            │
│   * confidence           │
└──────┬───────────────────┘
       │
       v
┌─────────────┐
│     END     │
└─────────────┘
```

#### Modelo de Decisión

```python
class RoutingDecision(BaseModel):
    agent_id: str           # 'code_generator', 'sprint_planner', 'none'
    reasoning: str          # Explicación de la decisión
    confidence: float       # 0.0 - 1.0
```

#### Implementación con LangGraph

```python
workflow = StateGraph(RouterState)

# Nodos
workflow.add_node("analyze_query", analyze_query_node)
workflow.add_node("make_routing_decision", routing_decision_node)

# Edges
workflow.set_entry_point("analyze_query")
workflow.add_edge("analyze_query", "make_routing_decision")
workflow.add_edge("make_routing_decision", END)

graph = workflow.compile()
```

### 2. Agent Registry

El sistema de registro gestiona el descubrimiento y las conexiones con agentes A2A.

#### Proceso de Descubrimiento

```
1. Registry.discover_and_register(url, id)
           │
           v
2. GET url/.well-known/agent.json
           │
           v
3. Parse AgentCard
   - name
   - description
   - capabilities
   - skills[]
           │
           v
4. Create A2AClient
   - httpx_client
   - agent_card
           │
           v
5. Register in agents dict
   agents[id] = RegisteredAgent
```

#### Estructura de RegisteredAgent

```python
@dataclass
class RegisteredAgent:
    name: str              # Nombre del agente
    url: str               # URL base
    agent_card: AgentCard  # Capacidades completas
    client: A2AClient      # Cliente A2A para comunicación
    skills: List[str]      # Tags de habilidades
    description: str       # Descripción
```

### 3. Agentes Especializados A2A

Cada agente especializado sigue una arquitectura modular estándar.

#### Componentes de un Agente

```
agent_folder/
├── agent.py              # Lógica del agente
├── agent_config.py       # Agent Card
├── agent_executor.py     # Integración A2A
└── main.py              # Servidor
```

#### Flujo de Procesamiento

```
Client Request
     │
     v
┌────────────────────┐
│ A2A Server         │
│ (Starlette/Uvicorn)│
└────────┬───────────┘
         │
         v
┌─────────────────────┐
│ DefaultRequestHandler│
└────────┬────────────┘
         │
         v
┌──────────────────────┐
│ AgentExecutor        │
│ - Validate request   │
│ - Extract thread_id  │
│ - Create/get task    │
└────────┬─────────────┘
         │
         v
┌──────────────────────┐
│ Agent (LangGraph)    │
│ - React Agent        │
│ - Memory (MemorySaver)│
│ - Streaming          │
└────────┬─────────────┘
         │
         v
┌──────────────────────┐
│ Stream Responses     │
│ - Progress updates   │
│ - Final result       │
└────────┬─────────────┘
         │
         v
     Client
```

## Protocolo A2A

### Agent Card (/.well-known/agent.json)

Cada agente expone su card para descubrimiento:

```json
{
  "name": "Agent Name",
  "description": "Agent description",
  "url": "http://localhost:PORT/",
  "version": "1.0.0",
  "defaultInputModes": ["text"],
  "defaultOutputModes": ["text"],
  "capabilities": {
    "streaming": true,
    "tools": false
  },
  "skills": [
    {
      "id": "skill_id",
      "name": "Skill Name",
      "description": "Skill description",
      "tags": ["tag1", "tag2"],
      "examples": ["example1", "example2"],
      "inputModes": ["text/plain"],
      "outputModes": ["text/plain"]
    }
  ]
}
```

### Message Format

```python
SendMessageRequest(
    id=str(uuid4()),
    params=MessageSendParams(**{
        'message': {
            'role': 'user',
            'parts': [{
                'kind': 'text',
                'text': user_query
            }],
            'messageId': uuid4().hex,
            'metadata': {
                'thread_id': conversation_id  # Para memoria
            }
        }
    })
)
```

## Flujo Completo del Sistema

### Caso de Uso: Generación de Código

```
1. User Query: "Create a Python function to sort a list"
                │
                v
2. RouterAgentSystem.process_query()
                │
                v
3. RouterAgent.route_query()
   ├─ Analyze Query Node
   │  └─ LLM analyzes intent
   └─ Make Routing Decision Node
      └─ Returns: RoutingDecision(
            agent_id='code_generator',
            reasoning='Query requests code generation',
            confidence=0.95
         )
                │
                v
4. AgentRegistry.get_agent('code_generator')
   └─ Returns: RegisteredAgent with A2AClient
                │
                v
5. agent.client.send_message(request)
   └─ A2A Protocol communication
                │
                v
6. Code Generator Agent
   ├─ AgentExecutor.execute()
   ├─ CodeGeneratorAgent.stream()
   └─ LangGraph React Agent processes
                │
                v
7. Streaming Response
   ├─ Progress: "💭 Analyzing requirements..."
   ├─ Progress: "💭 Generating code..."
   └─ Final: [Generated code]
                │
                v
8. Return to User
```

## Decisiones de Diseño

### 1. ¿Por qué LangGraph para el Router?

- **Flujo Estructurado**: Define claramente el proceso de decisión
- **Observabilidad**: Fácil de debuggear y entender
- **Extensibilidad**: Simple agregar nuevos nodos (ej. validación, logging)
- **State Management**: Gestión clara del estado entre nodos

### 2. ¿Por qué Registro Dinámico?

- **Flexibilidad**: Agregar/quitar agentes sin reinicios
- **Descubrimiento Automático**: Usa estándar A2A
- **Desacoplamiento**: Agentes independientes del router
- **Escalabilidad**: Fácil agregar más agentes

### 3. ¿Por qué Agentes Especializados?

- **Single Responsibility**: Cada agente hace una cosa bien
- **Mantenibilidad**: Fácil actualizar sin afectar otros
- **Expertise**: LLM optimizado por dominio
- **Reutilización**: Agentes usables por otros sistemas

## Patrones de Diseño Utilizados

### 1. Strategy Pattern
- **Dónde**: Router Agent selecciona agente según consulta
- **Beneficio**: Algoritmos intercambiables

### 2. Registry Pattern
- **Dónde**: AgentRegistry gestiona agentes
- **Beneficio**: Punto central de gestión

### 3. Factory Pattern
- **Dónde**: Creación de clientes A2A
- **Beneficio**: Encapsulación de creación

### 4. Chain of Responsibility
- **Dónde**: Procesamiento de mensajes en agentes
- **Beneficio**: Flujo claro de procesamiento

## Consideraciones de Escalabilidad

### Horizontal Scaling

Para escalar horizontalmente:

1. **Load Balancer**: Distribuir requests entre múltiples routers
2. **Agent Pool**: Múltiples instancias de cada agente especializado
3. **Registry Service**: Redis/etcd para registro distribuido
4. **Message Queue**: RabbitMQ/Kafka para comunicación async

### Vertical Scaling

Para mejor rendimiento:

1. **Caching**: Cache de AgentCards y routing decisions
2. **Connection Pooling**: Reusar conexiones HTTP
3. **Async Processing**: Todo async con asyncio
4. **Batch Processing**: Procesar múltiples queries en batch

## Monitoring y Observabilidad

### Métricas Clave

1. **Routing Metrics**
   - Decision time
   - Confidence scores
   - Agent selection distribution

2. **Agent Metrics**
   - Response times
   - Success/failure rates
   - Availability

3. **System Metrics**
   - Total requests
   - End-to-end latency
   - Error rates

### Logging Strategy

```python
logger.info(f"🔀 Routing query: {query[:100]}")
logger.info(f"🎯 Decision: {decision.agent_id} ({decision.confidence})")
logger.info(f"📤 Sending to: {agent.name}")
logger.info(f"✅ Response received")
```

## Seguridad

### Consideraciones

1. **Authentication**: API keys para agentes
2. **Authorization**: Validar permisos de operaciones
3. **Input Validation**: Sanitizar consultas de usuarios
4. **Rate Limiting**: Prevenir abuse
5. **Secure Communication**: HTTPS en producción

## Testing Strategy

### Unit Tests
- RouterAgent decisiones
- AgentRegistry descubrimiento
- Agentes individuales

### Integration Tests
- Router + Registry
- End-to-end flows
- Error scenarios

### Load Tests
- Múltiples consultas concurrentes
- Agent failover
- System limits

## Futuras Mejoras

1. **Dynamic Agent Discovery**
   - Service mesh integration
   - Automatic health checks

2. **Advanced Routing**
   - Multi-agent collaboration
   - Conditional routing
   - Fallback strategies

3. **Enhanced Capabilities**
   - Tool calling support
   - Multi-modal inputs
   - Real-time collaboration

4. **Production Features**
   - Distributed tracing
   - Circuit breakers
   - Retry policies

