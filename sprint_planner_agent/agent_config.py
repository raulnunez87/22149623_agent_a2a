from a2a.types import AgentCapabilities, AgentCard, AgentSkill

def create_sprint_planning_skill() -> AgentSkill:
    """
    Define la habilidad de planificación de sprints del agente.
    """
    return AgentSkill(
        id='sprint_planning',
        name='Sprint Planning',
        description='Plans and organizes Agile sprints with user stories, tasks, and estimations',
        tags=['agile', 'scrum', 'sprint', 'planning', 'project-management', 'backlog', 'roadmap'],
        examples=[
            'Plan a 2-week sprint for a mobile app development project',
            'Create user stories for an e-commerce checkout feature',
            'Distribute tasks for a team of 5 developers',
            'Prioritize the backlog for our Q1 roadmap',
            'Estimate story points for authentication features',
            'Create a sprint plan for migrating to microservices'
        ],
        inputModes=['text/plain'],
        outputModes=['text/plain']
    )

def create_public_agent_card(host='localhost', port=2002) -> AgentCard:
    """
    Crea la AgentCard para el agente de planificación de sprints.
    
    Esta card es descubierta por otros agentes a través de /.well-known/agent.json
    """
    return AgentCard(
        name='Sprint Planner Agent',
        description='A2A agent specialized in Agile sprint planning, backlog management, and project organization',
        url=f'http://{host}:{port}/',
        version='1.0.0',
        defaultInputModes=['text'],
        defaultOutputModes=['text'],
        capabilities=AgentCapabilities(
            streaming=True,
            tools=False
        ),
        skills=[create_sprint_planning_skill()],
    )

