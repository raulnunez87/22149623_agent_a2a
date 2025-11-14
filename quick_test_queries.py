#!/usr/bin/env python3
"""
Quick test script with example queries for video demo
"""

import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'router_agent'))

from router_agent.main import RouterAgentSystem

# Example queries organized by expected routing
TEST_QUERIES = {
    "code_generation": [
        "Generate a Python function to calculate factorial",
        "Create a REST API endpoint in Node.js for user authentication",
        "Write a React component for a login form with validation",
        "Generate a SQL query to find top 10 customers by revenue",
    ],
    "sprint_planning": [
        "Plan a 2-week sprint for mobile app development",
        "Create user stories for an authentication feature",
        "Help me estimate story points for a payment integration",
        "Plan sprint goals for our e-commerce platform",
    ],
    "no_match": [
        "What's the weather today?",
        "Tell me a joke",
        "What is the capital of France?",
    ]
}

async def test_query(system, query, category):
    """Test a single query"""
    print(f"\n{'='*70}")
    print(f"📝 QUERY ({category}): {query}")
    print(f"{'='*70}")
    
    result = await system.process_query(query, verbose=False)
    
    if result['status'] == 'success':
        print(f"✅ Routed to: {result['agent']}")
        print(f"💭 Reasoning: {result['routing_reasoning']}")
        print(f"🎯 Confidence: {result.get('confidence', 'N/A')}")
        print(f"\n📤 Response preview:")
        response = result['response'][:200] if len(result['response']) > 200 else result['response']
        print(response + ("..." if len(result['response']) > 200 else ""))
    else:
        print(f"❌ Status: {result['status']}")
        print(f"💬 Message: {result.get('message', 'Unknown error')}")

async def main():
    """Run interactive query tester"""
    system = RouterAgentSystem()
    
    print("🚀 Initializing Router Agent System...")
    success = await system.initialize()
    
    if not success:
        print("❌ Failed to initialize. Make sure agents are running!")
        print("\nStart agents with:")
        print("  Terminal 1: python code_generator_agent/main.py")
        print("  Terminal 2: python sprint_planner_agent/main.py")
        return
    
    print("\n" + "="*70)
    print("🎬 QUICK QUERY TESTER FOR VIDEO DEMO")
    print("="*70)
    
    while True:
        print("\n📋 Choose a test category:")
        print("  1. Code Generation queries (4 examples)")
        print("  2. Sprint Planning queries (4 examples)")
        print("  3. No Match queries (3 examples)")
        print("  4. Test ALL queries")
        print("  5. Custom query")
        print("  6. Exit")
        
        choice = input("\nYour choice (1-6): ").strip()
        
        if choice == "6":
            print("\n👋 Goodbye!")
            break
        elif choice == "5":
            custom_query = input("\n✍️  Enter your query: ").strip()
            if custom_query:
                await test_query(system, custom_query, "custom")
        elif choice in ["1", "2", "3"]:
            category_map = {
                "1": "code_generation",
                "2": "sprint_planning",
                "3": "no_match"
            }
            category = category_map[choice]
            
            print(f"\n🎯 Testing {category} queries...")
            for i, query in enumerate(TEST_QUERIES[category], 1):
                print(f"\n[Query {i}/{len(TEST_QUERIES[category])}]")
                await test_query(system, query, category)
                
                if i < len(TEST_QUERIES[category]):
                    input("\n⏸️  Press Enter for next query...")
        elif choice == "4":
            print("\n🎯 Testing ALL queries...")
            for category, queries in TEST_QUERIES.items():
                print(f"\n{'='*70}")
                print(f"📂 Category: {category.upper()}")
                print(f"{'='*70}")
                for query in queries:
                    await test_query(system, query, category)
                    await asyncio.sleep(1)
        else:
            print("❌ Invalid choice. Please enter 1-6.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
