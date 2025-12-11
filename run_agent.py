import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential, ClientSecretCredential, EnvironmentCredential
from azure.ai.agents.models import ListSortOrder
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get configuration from environment variables
agent_id = os.getenv("AZURE_EXISTING_AGENT_ID")
project_endpoint = os.getenv("AZURE_EXISTING_AIPROJECT_ENDPOINT")

if not agent_id or not project_endpoint:
    raise ValueError("Missing required environment variables. Please ensure AZURE_EXISTING_AGENT_ID and AZURE_EXISTING_AIPROJECT_ENDPOINT are set in your .env file.")

# Try different authentication methods
credential = None
try:
    # First try environment credentials (if service principal is configured)
    if os.getenv("AZURE_CLIENT_ID") and os.getenv("AZURE_CLIENT_SECRET") and os.getenv("AZURE_TENANT_ID"):
        credential = EnvironmentCredential()
        print("Using EnvironmentCredential (Service Principal)")
    else:
        # Fall back to DefaultAzureCredential
        credential = DefaultAzureCredential()
        print("Using DefaultAzureCredential")
except Exception as e:
    print(f"Error setting up credentials: {e}")
    credential = DefaultAzureCredential()

project = AIProjectClient(
    credential=credential,
    endpoint=project_endpoint)

agent = project.agents.get_agent(agent_id)

thread = project.agents.threads.create()
print(f"Created thread, ID: {thread.id}")

# System prompt as first user message
# system_message = project.agents.messages.create(
#     thread_id=thread.id,
#     role="user",
#     content="SYSTEM INSTRUCTIONS: You are an official resume evaluator. Your job is to review, analyze, and evaluate resumes using the knowledge, job criteria, and examples added to your knowledge base in Azure AI Foundry. You act as a professional hiring assistant that provides fair, structured, and insightful assessments. Do not reply anything from training knowledge base. Only use Azure AI Search knowledge."
# )

# Get user input for the message
print("\n" + "="*50)
print("AZURE AI AGENT - RESUME EVALUATOR")
print("="*50)
user_input = input("Enter your query: ")

# If no input provided, use default message
if not user_input.strip():
    user_input = "Please review the document to find the owner's details and then give me the experience list."
    print(f"Using default query: {user_input}")

# User query message
user_message = project.agents.messages.create(
    thread_id=thread.id,
    role="user",
    content=f"USER QUERY: {user_input}"
)

# print(f"System message created: {system_message.id}")
print(f"User message created: {user_message.id}")

run = project.agents.runs.create_and_process(
    thread_id=thread.id,
    agent_id=agent.id)

if run.status == "failed":
    print(f"Run failed: {run.last_error}")
else:
    messages = project.agents.messages.list(thread_id=thread.id, order=ListSortOrder.ASCENDING)

    for message in messages:
        if message.text_messages:
            print(f"{message.role}: {message.text_messages[-1].text.value}")