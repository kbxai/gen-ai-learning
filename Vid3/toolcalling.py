from dotenv import load_dotenv
load_dotenv()
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from rich import print
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

parser = StrOutputParser()



#Creating a tool
@tool
def get_textLen(txt: str) -> int:
    """Returns the length of the given text."""
    return len(txt)

tools = {
    "get_textLen": get_textLen
}

llm=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

#tool binding
llm_withTools = llm.bind_tools([get_textLen])

messages=[]
query = HumanMessage(content="What is the length of the text 'Hello, world!'?")
messages.append(query)

result = llm_withTools.invoke(messages)
messages.append(result)

if result.tool_calls:
    tool_name = result.tool_calls[0]['name']
    tool_message = tools[tool_name].invoke(result.tool_calls[0])
    messages.append(tool_message)

result = llm.invoke(messages)
print("FINAL RESULT: ", result.content)