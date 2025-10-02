import os
import gradio as gr
from helper import load_documents, getChunks
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from config import CHAT_MODEL
from config import knowledge

DB_NAME = "vector_db"


# ------------------ Setup ------------------ #
def build_vectorstore(knowledge_dir: str) -> Chroma:
    """Load docs, chunk, and create Chroma vectorstore."""
    documents = load_documents(knowledge_dir)
    chunks = getChunks(documents)
    embeddings = OpenAIEmbeddings()

    # Reset if exists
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
    """Create a conversational RAG chain with memory."""
    llm = ChatOpenAI(temperature=0.7, model_name=CHAT_MODEL)
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    retriever = vectorstore.as_retriever()
    return ConversationalRetrievalChain.from_llm(llm=llm, retriever=retriever, memory=memory)


# ------------------ Chatbot ------------------ #
vectorstore = build_vectorstore(knowledge)
conversation_chain = build_conversation_chain(vectorstore)


def respond(user_message, chat_history):
    """Send query to LangChain RAG pipeline and return answer."""
    result = conversation_chain.invoke({"question": user_message})
    bot_reply = result["answer"]
    chat_history.append((user_message, bot_reply))
    return "", chat_history


def clear_chat():
    """Clear chat history."""
    return None


# ------------------ Gradio UI ------------------ #
with gr.Blocks() as demo:
    gr.Markdown("## 💬 RAG Chatbot (LangChain + Gradio)")
    chatbot = gr.Chatbot()
    msg = gr.Textbox(placeholder="Ask me anything about your knowledge base...")
    send = gr.Button("Send")
    clear = gr.Button("Clear")

    send.click(respond, inputs=[msg, chatbot], outputs=[msg, chatbot])
    clear.click(clear_chat, inputs=None, outputs=chatbot)

if __name__ == "__main__":
    demo.launch()

