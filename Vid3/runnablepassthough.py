from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableParallel,RunnableLambda,RunnablePassthrough
from dotenv import load_dotenv

load_dotenv()
model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
parser = StrOutputParser()

code_prompt = ChatPromptTemplate.from_messages([
    ("system","you are code generator"),
    ("human","{topic}")
])

explain_prompt = ChatPromptTemplate.from_messages([
    ("system","you are code explainer"),
    ("human","{topic}")
])

topic = "Write a python function to calculate the factorial of a number."

seq = code_prompt | model | parser

seq2 = RunnableParallel({
    "code": RunnablePassthrough(),
    "explain": explain_prompt | model | parser
})

chain = seq | seq2

result = chain.invoke({
    "topic": topic,
    "code": topic
})

print("CODE: ",result['code'])
print("EXPLAIN: ",result['explain'])