from dotenv import load_dotenv
load_dotenv()

import os
import requests
from tavily import TavilyClient
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableLambda
from langchain.agents import create_agent
from rich import print
from langchain.agents.middleware import wrap_tool_call


# Har tool call se pehle user ki approval lo.
@wrap_tool_call
def human_approval(request, handler):
    """Middleware to ask for human approval before executing a tool."""
    tool_name = request.tool_call["name"]
    confirm = input(f"Allow tool '{tool_name}'? (yes/no): ").strip().lower()
    if confirm != "yes":
        return ToolMessage(
            content=f"Execution of tool '{tool_name}' was cancelled by the user.",
            tool_call_id=request.tool_call["id"],
        )

    return handler(request)



#Creating a tool
#Weather tool
@tool
def get_weather(city:str) -> str:
    """Get current weather of a city."""

    api_key = os.getenv("OPEN_WEATHER_API_KEY")
    if not api_key:
        return "Error: OPEN_WEATHER_API_KEY is not configured."

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=10,
        )
    except requests.RequestException:
        return "Error: Unable to fetch weather data due to a network error."

    data = response.json()

    if response.status_code != 200:
        return f"Error: {data.get('message', 'Unable to fetch weather data')}"

    temp = data['main']['temp']
    description = data['weather'][0]['description']

    return f"The current temperature in {city} is {temp}°C with {description}."


#search tool
@tool
def get_news(city:str) -> str:
    """Get latest news of a city."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Error: TAVILY_API_KEY is not configured."

    tavily_client = TavilyClient(api_key=api_key)
    search_response = tavily_client.search(
        query=f"latest news in {city}", max_results=3
    )
    search_results = search_response.get("results", [])

    if not search_results:
        return "No news found for the specified city."

    news_list = [
        f"{i + 1}. {result.get('title', 'Untitled')} - {result.get('url', '')}"
        for i, result in enumerate(search_results)
    ]

    return f"Latest news in {city}:\n" + "\n".join(news_list)


llm=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

agent = create_agent(
    model=llm,
    tools=[get_weather, get_news],
    middleware=[human_approval],
    system_prompt="You are a helpful assistant that can provide weather updates and the latest news for a given city. Use the provided tools to fetch the required information.",
    )

# User input ko agent ke messages state mein badlo.
def prepare_agent_input(user_text: str) -> dict[str, list[dict[str, str]]]:
    return {"messages": [{"role": "user", "content": user_text}]}


# RunnableSequence: input mapper ke baad LangGraph agent chalta hai.
agent_runnable = RunnableLambda(prepare_agent_input) | agent

print("Agent is ready, you can ask for weather updates or the latest news of a city. | Type 'exit' to quit.")
while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        print("Exiting the agent. Goodbye!")
        break

    # Get the agent's response
    result = agent_runnable.invoke(user_input)

    # Print the agent's response
    print(f"Agent: {result['messages'][-1].content}")