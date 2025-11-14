# Installation Fix Applied

## Problem
The original `requirements.txt` specified `a2a>=0.1.0`, but that package doesn't have the server functionality needed.

## Solution
The correct package is **`a2a-sdk[http-server]`** from PyPI.

### What was fixed:
1. ✅ Updated `requirements.txt` to use `a2a-sdk[http-server]>=0.3.12`
2. ✅ Updated `start_agents.sh` to use venv Python interpreter
3. ✅ Installed all required dependencies

### Installation steps:
```bash
cd 22149623_agent_a2a
source venv/bin/activate
pip install -r requirements.txt
```

### Running the project:
```bash
# Make sure you have .env file with OPENAI_API_KEY
echo "OPENAI_API_KEY=your_key_here" > .env

# Start all agents
./start_agents.sh
```

## Verification
Agent Card endpoint working: ✅
- http://localhost:2001/.well-known/agent.json (Code Generator)
- http://localhost:2002/.well-known/agent.json (Sprint Planner)
