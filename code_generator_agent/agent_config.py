from a2a.types import AgentCapabilities, AgentCard, AgentSkill

def create_code_generation_skill() -> AgentSkill:
    """
    Define la habilidad de generación de código del agente.
    """
    return AgentSkill(
        id='code_generation',
        name='Code Generation',
        description='Generates high-quality code in multiple programming languages based on requirements',
        tags=['code', 'generation', 'python', 'javascript', 'java', 'development', 'programming'],
        examples=[
            'Generate a Python function to calculate factorial',
            'Create a React component for a user profile card',
            'Write a REST API endpoint in Node.js for user authentication',
            'Generate a Java class for managing employee records',
            'Create a SQL query to find top customers by revenue'
        ],
        inputModes=['text/plain'],
        outputModes=['text/plain']
    )

def create_public_agent_card(host='localhost', port=2001) -> AgentCard:
    """
    Crea la AgentCard para el agente de generación de código.
    
    Esta card es descubierta por otros agentes a través de /.well-known/agent.json
    """
    return AgentCard(
        name='Code Generator Agent',
        description='A2A agent specialized in generating high-quality code across multiple programming languages',
        url=f'http://{host}:{port}/',
        version='1.0.0',
        defaultInputModes=['text'],
        defaultOutputModes=['text'],
        capabilities=AgentCapabilities(
            streaming=True,
            tools=False
        ),
        skills=[create_code_generation_skill()],
    )

