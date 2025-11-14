# Router Agent System - A2A Multi-Agent Architecture

Sistema de enrutamiento inteligente de agentes A2A utilizando LangGraph para decisiones basadas en LLM.

## 📋 Descripción del Proyecto

Este proyecto implementa una arquitectura multi-agente basada en el protocolo A2A (Agent-to-Agent) que incluye:

1. **Router Agent con LangGraph**: Analiza consultas de usuarios y toma decisiones de enrutamiento inteligentes usando un LLM
2. **Sistema de Registro**: Descubre, inicializa y gestiona múltiples conexiones de agentes A2A
3. **Dos Agentes Especializados A2A**:
   - **Code Generator Agent**: Especializado en generación de código
   - **Sprint Planner Agent**: Especializado en planificación de sprints ágiles

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                    ROUTER AGENT                          │
│  ┌────────────────────────────────────────────────┐     │
│  │         LangGraph Decision Engine               │     │
│  │  ┌──────────────┐    ┌──────────────┐         │     │
│  │  │ Analyze Query│ -> │ Make Decision│         │     │
│  │  └──────────────┘    └──────────────┘         │     │
│  └────────────────────────────────────────────────┘     │
│                         |                                │
│                         v                                │
│  ┌────────────────────────────────────────────────┐     │
│  │          Agent Registry System                  │     │
│  │  - Discovers agents via /.well-known/agent.json│     │
│  │  - Manages A2A connections                     │     │
│  │  - Tracks agent capabilities                   │     │
│  └────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────┘
                          |
         ┌────────────────┴────────────────┐
         v                                  v
┌──────────────────┐              ┌──────────────────┐
│ Code Generator   │              │ Sprint Planner   │
│     Agent        │              │     Agent        │
│  (Port 2001)     │              │  (Port 2002)     │
│                  │              │                  │
│ • Code generation│              │ • Sprint planning│
│ • Refactoring    │              │ • User stories   │
│ • Best practices │              │ • Task estimation│
└──────────────────┘              └──────────────────┘
```

## 🚀 Instalación y Configuración

### 1. Requisitos Previos

- Python 3.10+
- OpenAI API Key

### 2. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```bash
# OpenAI API Key (required)
OPENAI_API_KEY=tu_api_key_aqui

# Agent Ports (optional, defaults shown)
CODE_GENERATOR_PORT=2001
SPRINT_PLANNER_PORT=2002
ROUTER_AGENT_PORT=3000
```

## 📖 Uso

### Opción 1: Demo Completa Automática

Ejecuta el demo que muestra el sistema completo en acción:

```bash
# Terminal 1: Iniciar Code Generator Agent
cd code_generator_agent
python main.py

# Terminal 2: Iniciar Sprint Planner Agent
cd sprint_planner_agent
python main.py

# Terminal 3: Ejecutar Router Agent Demo
cd router_agent
python main.py
```

### Opción 2: Cliente de Prueba Interactivo

Usa el cliente de prueba para consultas personalizadas:

```bash
# Asegúrate de que los agentes especializados estén corriendo
python test_client.py
```

Opciones disponibles:
1. **Modo Interactivo**: Ingresa consultas personalizadas en tiempo real
2. **Consulta Única**: Prueba una consulta específica
3. **Múltiples Consultas**: Ejecuta un conjunto de pruebas predefinidas

### Opción 3: Script de Inicio Rápido

Usa el script de inicio para levantar todos los agentes:

```bash
chmod +x start_agents.sh
./start_agents.sh
```

## 🔍 Descubrimiento de Agentes (A2A Protocol)

Cada agente expone su **Agent Card** en el endpoint estándar A2A:

```
GET http://localhost:2001/.well-known/agent.json  # Code Generator
GET http://localhost:2002/.well-known/agent.json  # Sprint Planner
```

### Ejemplo de Agent Card

```json
{
  "name": "Code Generator Agent",
  "description": "A2A agent specialized in generating high-quality code",
  "url": "http://localhost:2001/",
  "version": "1.0.0",
  "capabilities": {
    "streaming": true,
    "tools": false
  },
  "skills": [
    {
      "id": "code_generation",
      "name": "Code Generation",
      "description": "Generates high-quality code in multiple programming languages",
      "tags": ["code", "generation", "python", "javascript"],
      "examples": [
        "Generate a Python function to calculate factorial",
        "Create a React component for a user profile card"
      ]
    }
  ]
}
```

## 🧠 Router Agent - Decisiones con LangGraph

El Router Agent usa **LangGraph** para crear un flujo de decisión estructurado:

### Flujo de Decisión

1. **Analyze Query Node**: 
   - Analiza la intención del usuario
   - Considera las capacidades de los agentes disponibles

2. **Make Routing Decision Node**:
   - Usa LLM con structured output
   - Retorna: `agent_id`, `reasoning`, `confidence`

### Ejemplo de Decisión

```python
RoutingDecision(
    agent_id='code_generator',
    reasoning='The query asks for code generation, which matches the Code Generator Agent capabilities',
    confidence=0.95
)
```

## 📁 Estructura del Proyecto

```
22149623_agent_a2a/
├── README.md                      # Este archivo
├── requirements.txt               # Dependencias Python
├── .env.example                  # Template de variables de entorno
├── test_client.py                # Cliente de prueba
├── start_agents.sh               # Script de inicio rápido
│
├── code_generator_agent/         # Agente Especializado #1
│   ├── agent.py                  # Lógica del agente con LangGraph
│   ├── agent_config.py           # Agent Card y configuración
│   ├── agent_executor.py         # Integración con protocolo A2A
│   └── main.py                   # Servidor A2A
│
├── sprint_planner_agent/         # Agente Especializado #2
│   ├── agent.py                  # Lógica del agente con LangGraph
│   ├── agent_config.py           # Agent Card y configuración
│   ├── agent_executor.py         # Integración con protocolo A2A
│   └── main.py                   # Servidor A2A
│
└── router_agent/                 # Router Agent con LangGraph
    ├── router.py                 # Lógica de enrutamiento con LangGraph
    ├── registry.py               # Sistema de registro de agentes
    └── main.py                   # Sistema integrado
```

## 🎯 Ejemplos de Uso

### Consulta de Generación de Código

```
USER: "Create a Python function to validate email addresses"

ROUTER DECISION:
  Agent: code_generator
  Confidence: 0.95
  Reasoning: Query requests code generation in Python

RESPONSE:
  [Generated code with validation function]
```

### Consulta de Planificación de Sprint

```
USER: "Plan a 2-week sprint for our mobile app team"

ROUTER DECISION:
  Agent: sprint_planner
  Confidence: 0.93
  Reasoning: Query requests sprint planning for a development team

RESPONSE:
  [Detailed sprint plan with user stories and tasks]
```

### Consulta Sin Agente Coincidente

```
USER: "What's the weather today?"

ROUTER DECISION:
  Agent: none
  Confidence: 0.88
  Reasoning: Query doesn't match any specialized agent capabilities

RESPONSE:
  No specialized agent available for this query
```

## 🔧 Componentes Clave

### 1. AgentRegistry (registry.py)

- **Descubrimiento Automático**: Conecta a `/.well-known/agent.json`
- **Gestión de Conexiones**: Mantiene clientes A2A para cada agente
- **Cache de Capacidades**: Almacena skills y capabilities

### 2. RouterAgent (router.py)

- **LangGraph Integration**: Usa StateGraph para flujo de decisión
- **LLM-Powered Routing**: Decisiones inteligentes basadas en contexto
- **Structured Output**: Retorna decisiones con razonamiento explícito

### 3. Agentes Especializados

Cada agente implementa:
- **Agent Class**: Lógica con LangGraph React Agent
- **Agent Config**: Agent Card con skills y capabilities
- **Agent Executor**: Integración con protocolo A2A
- **Main Server**: Servidor A2A con Starlette/Uvicorn

## 🧪 Testing

### Tests Unitarios

```bash
# Test del sistema de registro
python -m pytest tests/test_registry.py

# Test del router
python -m pytest tests/test_router.py
```

### Tests de Integración

```bash
# Test completo del sistema
python test_client.py
```

## 📊 Métricas y Observabilidad

El sistema incluye logging detallado:

- 🔍 Descubrimiento de agentes
- 🧠 Análisis de consultas
- 🎯 Decisiones de enrutamiento
- 📤 Comunicación con agentes
- ✅ Resultados de ejecución

## 🛠️ Desarrollo

### Agregar un Nuevo Agente Especializado

1. Crear estructura de carpeta:
```bash
mkdir my_new_agent
cd my_new_agent
```

2. Implementar los componentes:
   - `agent.py`: Lógica con LangGraph
   - `agent_config.py`: Agent Card
   - `agent_executor.py`: Integración A2A
   - `main.py`: Servidor

3. Registrar en `router_agent/main.py`:
```python
await registry.discover_and_register(
    'http://localhost:2003',
    'my_new_agent'
)
```

## 📝 Protocolo A2A

Este proyecto implementa el protocolo A2A estándar:

- ✅ Agent Card en `/.well-known/agent.json`
- ✅ Message format estándar
- ✅ Task management
- ✅ Streaming support
- ✅ Error handling

## 🎥 Video de Demostración

[Link al video de demostración - máximo 5 minutos]

El video incluye:
1. Inicio de los agentes especializados
2. Demostración del Router Agent
3. Ejemplos de enrutamiento inteligente
4. Casos de uso reales

## 👥 Autor

**ID Estudiante**: 22149623

## 📄 Licencia

Este proyecto es parte de un reto académico.

## 🔗 Referencias

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [A2A Protocol Specification](https://github.com/google/a2a)
- Material del módulo M5 (carpetas part-1, part-2, part-3)

