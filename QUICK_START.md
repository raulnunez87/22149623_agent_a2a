# ⚡ QUICK START - 3 Steps to Run

## Step 1: Stop any existing agents
```bash
./kill_agents.sh
```

## Step 2: In your current terminal (where venv is activated)
```bash
python code_generator_agent/main.py
```

You should see:
```
✅ OpenAI API Key found - initializing Code Generator Agent
🚀 Code Generator Agent starting on 0.0.0.0:2001
📋 Agent Card available at: http://0.0.0.0:2001/.well-known/agent.json
INFO:     Uvicorn running on http://0.0.0.0:2001 (Press CTRL+C to quit)
```

## Step 3: Test it works
Open a **new terminal** and run:
```bash
curl http://localhost:2001/.well-known/agent.json
```

You should see the Agent Card JSON response! ✅

---

## To run ALL agents:
See detailed instructions in `RUNNING.md`
