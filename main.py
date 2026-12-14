from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

llm=ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)

agent=create_agent(
    model=llm,
    system_prompt="You are a helpful assistant"
)
for i in range(5):
    user=input("Ask me anything: ")
    response = agent.invoke({
            "messages": [
                {"role": "user", "content": user}
            ]
    })
    print(response["messages"][-1].text )