import os
from helper import load_documents, getChunks
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from config import CHAT_MODEL
from config import knowledge
DB_NAME = "vector_db"


def build_vectorstore(knowledge_dir: str) -> Chroma:
    """Load documents, chunk them, and build (or rebuild) Chroma vectorstore."""
    documents = load_documents(knowledge_dir)
    chunks = getChunks(documents)

    embeddings = OpenAIEmbeddings()

    # Reset collection if already exists
    if os.path.exists(DB_NAME):
        Chroma(persist_directory=DB_NAME, embedding_function=embeddings).delete_collection()

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_NAME
    )
    print(f"✅ Vectorstore created with {vectorstore._collection.count()} chunks")
    return vectorstore


def build_conversation_chain(vectorstore: Chroma) -> ConversationalRetrievalChain:
    """Create a conversational retrieval chain with memory."""
    llm = ChatOpenAI(temperature=0.7, model_name=CHAT_MODEL)
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    retriever = vectorstore.as_retriever()
    return ConversationalRetrievalChain.from_llm(llm=llm, retriever=retriever, memory=memory)


def run_query(conversation_chain: ConversationalRetrievalChain, query: str):
    """Send a query to the chain and print the answer."""
    result = conversation_chain.invoke({"question": query})
    print("💬", result["answer"])


if __name__ == "__main__":


    # Build knowledge base
    vectorstore = build_vectorstore(knowledge)

    # Set up chatbot
    conversation_chain = build_conversation_chain(vectorstore)

    # Example query
    run_query(conversation_chain, "Can you describe Insurellm in a few sentences?")
