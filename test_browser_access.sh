#!/bin/bash

echo "=========================================="
echo "  Testing Agent Access"
echo "=========================================="
echo ""

# Check if agent is running
if lsof -ti :2001 >/dev/null 2>&1; then
    echo "✅ Agent is running on port 2001"
    echo ""
    
    # Test the Agent Card endpoint
    echo "📋 Agent Card Response:"
    echo ""
    curl -s http://localhost:2001/.well-known/agent.json | python -m json.tool | head -30
    echo ""
    echo "=========================================="
    echo "✅ Agent is working!"
    echo ""
    echo "📍 Open this URL in your browser:"
    echo "   http://localhost:2001/.well-known/agent.json"
    echo ""
    echo "⚠️  Note: Don't use http://localhost:2001/ (root)"
    echo "   The agent only responds to the /.well-known/agent.json endpoint"
    echo "=========================================="
else
    echo "❌ Agent is NOT running on port 2001"
    echo ""
    echo "To start the agent:"
    echo "  1. Open your terminal with venv activated"
    echo "  2. Run: python code_generator_agent/main.py"
    echo ""
fi
