import os
from typing import TypedDict, Annotated, Sequence
import operator
from dotenv import load_dotenv

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

load_dotenv()

# --------------------------------------------
# STATE
# --------------------------------------------
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    intent: str
    context: str


# --------------------------------------------
# MODELS - Using Open Source Models
# --------------------------------------------
# Using Ollama with Llama 3.2:3B
llm = ChatOllama(model="llama3.2:3b", temperature=0.3)

# Using ollama embeddings for embeddings
embeddings = OllamaEmbeddings(
    model="llama3.2:3b",
    base_url="http://localhost:11434"
)
# Initialize Chroma vector store
vectorstore = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings
)


# --------------------------------------------
# AGENT 1 — INTENT CLASSIFIER
# --------------------------------------------
def intent_classifier_node(state: AgentState):
    query = state["messages"][-1].content

    prompt = ChatPromptTemplate.from_template("""
        Classify the user query into one of these categories:
        - Billing: Questions about payments, invoices, refunds, pricing
        - Technical: Issues with devices, software, errors, bugs
        - General: Everything else including account, shipping, support

        Return only the category name.

        User Query: {query}
        Category:
    """)

    result = (prompt | llm).invoke({"query": query})
    intent = result.content.strip()

    # Default to General if unclear
    if intent not in ["Billing", "Technical", "General"]:
        intent = "General"

    return {"intent": intent}


# --------------------------------------------
# AGENT 2 — KNOWLEDGE RETRIEVER
# --------------------------------------------
def knowledge_retriever_node(state: AgentState):
    query = state["messages"][-1].content
    intent = state["intent"]

    # Search the vector store
    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 3}
    )

    docs = retriever.invoke(query) or []
    
    # Filter by intent if metadata contains category
    filtered_docs = []
    for doc in docs:
        if "category" in doc.metadata:
            if doc.metadata["category"] == intent:
                filtered_docs.append(doc)
        else:
            filtered_docs.append(doc)
    
    # If no filtered docs, use all docs
    if not filtered_docs:
        filtered_docs = docs
    
    context = "\n\n".join([d.page_content for d in filtered_docs[:3]])

    return {"context": context if context else "No relevant information found in knowledge base."}


# --------------------------------------------
# AGENT 3 — RESPONSE GENERATOR
# --------------------------------------------
def response_generator_node(state: AgentState):
    query = state["messages"][-1].content
    context = state["context"]
    intent = state["intent"]

    prompt = ChatPromptTemplate.from_template("""
        You are a helpful customer support agent.
        
        User's Query: {query}
        Query Type: {intent}
        
        Relevant Information from Knowledge Base:
        {context}
        
        Instructions:
        1. Answer the user's question based on the knowledge base information above
        2. If the knowledge base doesn't have relevant information, say:
           "I don't have specific information about that in my knowledge base. Please contact support@example.com for further assistance."
        3. Keep your response concise and helpful
        4. If it's a technical issue, provide step-by-step instructions
        5. If it's a billing issue, be clear about processes and timelines
        
        Response:
    """)

    final_answer = (prompt | llm).invoke({
        "query": query,
        "intent": intent,
        "context": context
    })

    return {"messages": [final_answer]}


# --------------------------------------------
# GRAPH DEFINITION - 3 Agents
# --------------------------------------------
workflow = StateGraph(AgentState)

workflow.add_node("classifier", intent_classifier_node)
workflow.add_node("retriever", knowledge_retriever_node)
workflow.add_node("generator", response_generator_node)

workflow.set_entry_point("classifier")
workflow.add_edge("classifier", "retriever")
workflow.add_edge("retriever", "generator")
workflow.add_edge("generator", END)

app_graph = workflow.compile()