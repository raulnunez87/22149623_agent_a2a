#!/bin/bash

# Script para iniciar todos los agentes del sistema
# Uso: ./start_agents.sh

echo "=========================================="
echo "  Router Agent System - Startup Script"
echo "=========================================="
echo ""

# Verificar que existe .env
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create a .env file with your OPENAI_API_KEY"
    echo "You can copy .env.example as a starting point:"
    echo "  cp .env.example .env"
    exit 1
fi

# Función para matar procesos al salir
cleanup() {
    echo ""
    echo "=========================================="
    echo "  Stopping all agents..."
    echo "=========================================="
    kill $CODE_GEN_PID 2>/dev/null
    kill $SPRINT_PID 2>/dev/null
    exit 0
}

# Registrar función de limpieza
trap cleanup SIGINT SIGTERM

# Iniciar Code Generator Agent
echo "🚀 Starting Code Generator Agent (port 2001)..."
cd code_generator_agent
../venv/bin/python main.py > ../logs/code_generator.log 2>&1 &
CODE_GEN_PID=$!
cd ..
echo "   PID: $CODE_GEN_PID"

# Esperar un momento para que inicie
sleep 3

# Iniciar Sprint Planner Agent
echo "🚀 Starting Sprint Planner Agent (port 2002)..."
cd sprint_planner_agent
../venv/bin/python main.py > ../logs/sprint_planner.log 2>&1 &
SPRINT_PID=$!
cd ..
echo "   PID: $SPRINT_PID"

# Esperar a que los agentes estén listos
sleep 3

echo ""
echo "=========================================="
echo "✅ All agents started successfully!"
echo "=========================================="
echo ""
echo "Available agents:"
echo "  • Code Generator Agent: http://localhost:2001"
echo "  • Sprint Planner Agent: http://localhost:2002"
echo ""
echo "Agent Cards:"
echo "  • http://localhost:2001/.well-known/agent.json"
echo "  • http://localhost:2002/.well-known/agent.json"
echo ""
echo "=========================================="
echo "Now you can run the Router Agent:"
echo "  cd router_agent && python main.py"
echo ""
echo "Or run the test client:"
echo "  python test_client.py"
echo "=========================================="
echo ""
echo "Press Ctrl+C to stop all agents"
echo ""

# Mantener el script corriendo
wait

