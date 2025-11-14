#!/bin/bash
# Script to stop all running agents

echo "🛑 Stopping all agents..."

# Kill processes on agent ports
for port in 2001 2002 3000; do
    if lsof -ti :$port >/dev/null 2>&1; then
        echo "   Killing process on port $port..."
        lsof -ti :$port | xargs kill -9 2>/dev/null
    fi
done

# Also kill by process name
pkill -f "code_generator_agent/main.py" 2>/dev/null
pkill -f "sprint_planner_agent/main.py" 2>/dev/null
pkill -f "router_agent/main.py" 2>/dev/null

echo "✅ All agents stopped"
