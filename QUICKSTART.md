# 🚀 Quick Start Guide

Guía rápida para poner en marcha el sistema Router Agent en menos de 5 minutos.

## ⚡ Setup Rápido (3 minutos)

### 1. Clonar e Instalar (1 min)

```bash
# Navegar al proyecto
cd 22149623_agent_a2a

# Crear entorno virtual (recomendado)
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Configurar API Key (30 segundos)

```bash
# Crear archivo .env
echo "OPENAI_API_KEY=tu_api_key_aqui" > .env
```

### 3. Iniciar Agentes (1 min)

**Opción A: Usando script (recomendado)**

```bash
./start_agents.sh
```

**Opción B: Manual (3 terminales)**

```bash
# Terminal 1: Code Generator
cd code_generator_agent && python main.py

# Terminal 2: Sprint Planner
cd sprint_planner_agent && python main.py

# Terminal 3: Router Agent Demo
cd router_agent && python main.py
```

### 4. Probar el Sistema (30 segundos)

```bash
# En una nueva terminal
python test_client.py
# Selecciona opción 1 (Interactive mode)
```

## 💡 Primeros Pasos

### Prueba 1: Generación de Código

```
Your query: Generate a Python function to reverse a string
```

**Esperado:**
- Router enruta a `code_generator`
- Recibimos código Python funcional

### Prueba 2: Planificación de Sprint

```
Your query: Plan a sprint for a team of 3 developers
```

**Esperado:**
- Router enruta a `sprint_planner`
- Recibimos plan de sprint detallado

### Prueba 3: Consulta No Coincidente

```
Your query: What is the capital of France?
```

**Esperado:**
- Router retorna `no_agent_match`
- Sistema indica que no hay agente apropiado

## 🔍 Verificar que Todo Funciona

### Comprobar Agentes Activos

```bash
# Code Generator Agent
curl http://localhost:2001/.well-known/agent.json

# Sprint Planner Agent
curl http://localhost:2002/.well-known/agent.json
```

Deberías ver las Agent Cards en formato JSON.

### Comprobar Logs

Si algo no funciona, revisa los logs:

```bash
# Si usaste start_agents.sh
tail -f logs/code_generator.log
tail -f logs/sprint_planner.log
```

## 🎯 Casos de Uso Comunes

### 1. Desarrollo de Código

**Consultas que funcionan:**
- "Create a REST API endpoint in Python"
- "Generate a React component for user login"
- "Write a function to validate email addresses"
- "Refactor this code to use async/await"

### 2. Gestión de Proyectos

**Consultas que funcionan:**
- "Plan a 2-week sprint for mobile app development"
- "Create user stories for an authentication feature"
- "Estimate story points for a payment integration"
- "Prioritize backlog for Q1 release"

## 🐛 Troubleshooting Rápido

### Error: "OPENAI_API_KEY not found"

```bash
# Verificar que .env existe
cat .env

# Si no existe, crearlo
echo "OPENAI_API_KEY=tu_api_key_real" > .env
```

### Error: "Cannot connect to agent"

```bash
# Verificar que los agentes están corriendo
lsof -i :2001  # Code Generator
lsof -i :2002  # Sprint Planner

# Si no están corriendo, iniciarlos
./start_agents.sh
```

### Error: "Module not found"

```bash
# Reinstalar dependencias
pip install -r requirements.txt
```

### Puerto ya en uso

```bash
# Cambiar puertos en .env
echo "CODE_GENERATOR_PORT=3001" >> .env
echo "SPRINT_PLANNER_PORT=3002" >> .env
```

## 📊 Entender la Salida

### Routing Decision

```
🎯 ROUTING DECISION:
   Agent: code_generator
   Confidence: 0.95
   Reasoning: Query requests code generation in Python
```

- **Agent**: ID del agente seleccionado
- **Confidence**: 0-1, qué tan seguro está el router
- **Reasoning**: Por qué tomó esa decisión

### Status Codes

- `success`: Consulta procesada correctamente
- `no_agent_match`: No hay agente apropiado
- `agent_not_found`: Agente no está registrado
- `error`: Error en el procesamiento

## 🎨 Personalización Rápida

### Cambiar el Modelo LLM

En `router_agent/router.py`:

```python
self.model = ChatOpenAI(model='gpt-4o', temperature=0.2)
#                              ^^^^^^ Cambiar aquí
```

### Ajustar Logging

En cualquier archivo Python:

```python
logging.basicConfig(level=logging.DEBUG)  # Más detalle
logging.basicConfig(level=logging.WARNING)  # Menos detalle
```

## 📚 Siguientes Pasos

1. **Leer la Documentación Completa**: `README.md`
2. **Entender la Arquitectura**: `ARCHITECTURE.md`
3. **Agregar Tu Propio Agente**: Ver sección en README
4. **Explorar el Código**: Revisar comentarios en el código

## 🎓 Conceptos Clave

### LangGraph
- Framework para crear workflows con LLMs
- Usado en el Router Agent para decisiones estructuradas

### Protocolo A2A
- Estándar para comunicación entre agentes
- Agent Cards en `/.well-known/agent.json`
- Formato de mensajes estructurado

### Agent Registry
- Sistema de descubrimiento de agentes
- Gestiona conexiones y capacidades
- Permite agregar agentes dinámicamente

## ⏱️ Tiempos Esperados

- **Routing Decision**: 1-3 segundos
- **Code Generation**: 5-15 segundos
- **Sprint Planning**: 10-20 segundos
- **Agent Discovery**: < 1 segundo

## 🆘 Necesitas Ayuda?

1. Revisar logs detallados
2. Verificar que todos los puertos están disponibles
3. Confirmar que OPENAI_API_KEY es válida
4. Revisar ARCHITECTURE.md para entender el flujo

## ✅ Checklist de Verificación

- [ ] Python 3.10+ instalado
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] `.env` creado con `OPENAI_API_KEY`
- [ ] Code Generator Agent corriendo (puerto 2001)
- [ ] Sprint Planner Agent corriendo (puerto 2002)
- [ ] Agent Cards accesibles vía HTTP
- [ ] Test client funciona

Si todos los items están marcados, ¡estás listo para usar el sistema! 🎉

