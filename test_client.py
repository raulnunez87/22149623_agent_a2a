"""
Cliente de prueba para el sistema Router Agent

Este script permite probar el sistema completo de enrutamiento
de agentes A2A con consultas personalizadas.
"""

import asyncio
import sys
from pathlib import Path

# Agregar router_agent al path
sys.path.insert(0, str(Path(__file__).parent / 'router_agent'))

from router_agent.main import RouterAgentSystem
from dotenv import load_dotenv
import os


async def test_single_query(query: str):
    """
    Prueba una consulta única en el sistema.
    
    Args:
        query: Consulta a probar
    """
    system = RouterAgentSystem()
    
    try:
        print("🚀 Initializing Router Agent System...")
        success = await system.initialize()
        
        if not success:
            print("❌ Failed to initialize system")
            return
        
        print(f"\n{'='*60}")
        print("Testing query:")
        print(f"{'='*60}")
        
        result = await system.process_query(query, verbose=True)
        
        print(f"\n{'='*60}")
        print("RESULT:")
        print(f"{'='*60}")
        
        if result['status'] == 'success':
            print(f"✅ Agent: {result['agent']}")
            print(f"✅ Routing Reasoning: {result['routing_reasoning']}")
            print(f"\nResponse from agent:")
            print(result['response'])
        else:
            print(f"Status: {result['status']}")
            print(f"Message: {result.get('message', 'N/A')}")
        
    finally:
        await system.close()


async def test_multiple_queries():
    """
    Prueba múltiples consultas de diferentes tipos.
    """
    system = RouterAgentSystem()
    
    try:
        print("🚀 Initializing Router Agent System...")
        success = await system.initialize()
        
        if not success:
            print("❌ Failed to initialize system")
            return
        
        # Consultas de prueba variadas
        test_queries = [
            # Code Generation
            "Write a Python function that sorts a list of dictionaries by a specific key",
            "Create a JavaScript async function to fetch data from an API",
            
            # Sprint Planning
            "Create a sprint plan for a team of 4 developers working on an e-commerce platform",
            "Generate user stories for a mobile app login feature",
            
            # Edge cases
            "What is the capital of France?",  # No matching agent
            "Help me refactor this code",  # Ambiguous - should route to code generator
        ]
        
        results = []
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n{'='*60}")
            print(f"Test {i}/{len(test_queries)}")
            print(f"Query: {query}")
            print(f"{'='*60}")
            
            result = await system.process_query(query, verbose=False)
            results.append({
                'query': query,
                'result': result
            })
            
            # Mostrar resumen
            if result['status'] == 'success':
                print(f"✅ Routed to: {result['agent']}")
            elif result['status'] == 'no_agent_match':
                print(f"⚠️  No agent match")
            else:
                print(f"❌ Error: {result.get('message', 'Unknown')}")
            
            await asyncio.sleep(1)
        
        # Resumen final
        print(f"\n{'='*60}")
        print("TEST SUMMARY")
        print(f"{'='*60}")
        
        success_count = sum(1 for r in results if r['result']['status'] == 'success')
        print(f"Total queries: {len(results)}")
        print(f"Successful: {success_count}")
        print(f"No match: {sum(1 for r in results if r['result']['status'] == 'no_agent_match')}")
        print(f"Errors: {sum(1 for r in results if r['result']['status'] == 'error')}")
        
    finally:
        await system.close()


async def interactive_mode():
    """
    Modo interactivo para probar consultas personalizadas.
    """
    system = RouterAgentSystem()
    
    try:
        print("🚀 Initializing Router Agent System...")
        success = await system.initialize()
        
        if not success:
            print("❌ Failed to initialize system")
            return
        
        print("\n" + "="*60)
        print("🎮 INTERACTIVE MODE")
        print("="*60)
        print("Enter your queries (type 'exit' to quit)")
        print("="*60)
        
        while True:
            print("\n📝 Your query: ", end="")
            query = input().strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not query:
                continue
            
            result = await system.process_query(query, verbose=True)
            
            # Mostrar resultado simplificado
            print("\n" + "="*60)
            if result['status'] == 'success':
                print(f"✅ Handled by: {result['agent']}")
            elif result['status'] == 'no_agent_match':
                print(f"⚠️  {result['message']}")
            else:
                print(f"❌ Error occurred")
            print("="*60)
    
    finally:
        await system.close()


def main():
    """Punto de entrada principal."""
    load_dotenv()
    
    if not os.getenv('OPENAI_API_KEY'):
        print("🚨 Error: OPENAI_API_KEY not found!")
        sys.exit(1)
    
    # Menú de opciones
    print("="*60)
    print("Router Agent Test Client")
    print("="*60)
    print("1. Interactive mode")
    print("2. Test single query")
    print("3. Test multiple queries")
    print("="*60)
    
    choice = input("Select option (1-3): ").strip()
    
    if choice == '1':
        asyncio.run(interactive_mode())
    elif choice == '2':
        query = input("Enter your query: ").strip()
        asyncio.run(test_single_query(query))
    elif choice == '3':
        asyncio.run(test_multiple_queries())
    else:
        print("Invalid option")


if __name__ == '__main__':
    main()

