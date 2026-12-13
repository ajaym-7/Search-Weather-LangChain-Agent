import os
import certifi
import requests
from functools import lru_cache
from dotenv import load_dotenv

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain import hub
from langchain_core.tools import tool
from langchain.agents import create_react_agent, AgentExecutor


# Load environment variables from .\research\env file

os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHERSTACK_API_KEY = os.getenv("WEATHERSTACK_API_KEY")


# example usage of TavilySearchResults tool
search_tool = TavilySearchResults(max_results=2)
# result = search_tool.invoke("Give me simple orange cake recipe")
# result


# weather search tool


@tool
def search_weather_tool(location: str) -> str:
    """Searches for the current weather in a given location."""
    url = f"http://api.weatherstack.com/current?access_key={WEATHERSTACK_API_KEY}&query={location}"
    response = requests.get(url)
    if response.status_code != 200:
        raise RuntimeError(f"Weather API error {response.status_code}: {response.text}")
    data = response.json()
    if "current" not in data:
        raise ValueError(f"No weather data found for location: {location}")
    current_weather = data["current"]
    return f"The current temperature in {location} is {current_weather['temperature']}°C with {current_weather['weather_descriptions'][0]}."


# LLM setup

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

def _invoke_gemini(prompt, **kwargs):
    payload = {"contents": [{"parts": [{"text": str(prompt)}]}]}
    stop = kwargs.get("stop")
    if stop:
        payload["generationConfig"] = {"stopSequences": stop}
    response = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
        headers={"x-goog-api-key": GEMINI_API_KEY},
        json=payload,
        timeout=30,
    )
    if not response.ok:
        raise RuntimeError(
            f"Gemini API error {response.status_code}: {response.text}"
        )
    text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    return AIMessage(content=text)

llm = RunnableLambda(_invoke_gemini)

# response = llm.invoke("tell me a dad joke")
# response


tools = [search_tool]




@lru_cache(maxsize=1)
def get_agent_executor() -> AgentExecutor:
    prompt = hub.pull("hwchase17/react")
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)
    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
    )
