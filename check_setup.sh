#!/bin/bash

echo "=========================================="
echo "  Checking Project Setup"
echo "=========================================="
echo ""

# Check venv
if [ -d "venv" ]; then
    echo "✅ Virtual environment found"
else
    echo "❌ Virtual environment not found"
    exit 1
fi

# Check .env
if [ -f ".env" ]; then
    echo "✅ .env file found"
    if grep -q "OPENAI_API_KEY=" .env; then
        echo "✅ OPENAI_API_KEY configured"
    else
        echo "⚠️  OPENAI_API_KEY not set in .env"
    fi
else
    echo "❌ .env file not found"
    echo "   Create one with: cp env.template .env"
    exit 1
fi

# Check a2a-sdk
echo ""
echo "Checking dependencies..."
if ./venv/bin/python -c "from a2a.server.apps import A2AStarletteApplication" 2>/dev/null; then
    echo "✅ a2a-sdk installed correctly"
else
    echo "❌ a2a-sdk not installed or missing dependencies"
    echo "   Run: ./venv/bin/pip install -r requirements.txt"
    exit 1
fi

# Check langchain
if ./venv/bin/python -c "import langchain" 2>/dev/null; then
    echo "✅ langchain installed"
else
    echo "❌ langchain not installed"
    exit 1
fi

# Check langgraph
if ./venv/bin/python -c "import langgraph" 2>/dev/null; then
    echo "✅ langgraph installed"
else
    echo "❌ langgraph not installed"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ All checks passed!"
echo "=========================================="
echo ""
echo "You can now run:"
echo "  ./start_agents.sh"
echo ""
