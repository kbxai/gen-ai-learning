from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableParallel,RunnableLambda
from dotenv import load_dotenv

load_dotenv()
model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
parser = StrOutputParser()

short_prompt = ChatPromptTemplate.from_messages([
    "Explain {topic} in simple terms."])

detailed_prompt = ChatPromptTemplate.from_messages([
    "Explain {topic} in detail, including examples and applications."])


chain = RunnableParallel({
    "short": RunnableLambda(lambda x: x['short']) | short_prompt | model | parser,
    "detailed": RunnableLambda(lambda x: x['detailed']) | detailed_prompt | model | parser
})

result = chain.invoke({
    "short": {"topic": "Machine Learning"},
    "detailed": {"topic": "deep learning"}
})

print("SHORT: ",result['short'])
print("DETAILED: ",result['detailed'])