from dotenv import load_dotenv
load_dotenv()

from agno.agent import Agent
from agno.models.openai import OpenAIChat

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    instructions="""
Você é um SDR técnico.
Responda sempre em português.
"""
)

response = agent.run("Explique em uma frase o que é monitoramento.")
print(response.content)