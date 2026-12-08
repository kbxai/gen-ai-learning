from dotenv import load_dotenv
load_dotenv()

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI


parser = StrOutputParser()
search_tool = TavilySearchResults(max_results=5)

llm=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

prompt=ChatPromptTemplate.from_messages([
    ("system","You are a news summarizer"),
    ("human","Summarize the following news article in simple terms: {news}")
])

chain = prompt | llm | parser

news_result = search_tool.run("Latest Advancements in AI Technology of 2026")


result = chain.invoke({
    "news": news_result
})

print("NEWS: ",result)