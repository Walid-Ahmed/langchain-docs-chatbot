
import os
import glob
from langchain_community.document_loaders import DirectoryLoader, TextLoader
import os
import glob
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import CharacterTextSplitter


def load_documents(base_path="knowledge-base/*", text_loader_kwargs=None):
    """
    Load all markdown files from folders under base_path.
    Each folder becomes a 'doc_type' in the metadata.

    Args:
        base_path (str): Glob path to folders. Default is 'knowledge-base/*'.
        text_loader_kwargs (dict): Extra kwargs for TextLoader.
                                   Default {'encoding': 'utf-8'}.

    Returns:
        list: A list of LangChain Document objects.
    """
    if text_loader_kwargs is None:
        text_loader_kwargs = {'encoding': 'utf-8'}
        # For Windows users having encoding issues, you can try:
        # text_loader_kwargs = {'autodetect_encoding': True}

    documents = []
    folders = glob.glob(base_path)

    for folder in folders:
        # Use the folder name itself as a label for document type
        doc_type = os.path.basename(folder)

        # Create a loader to read all .md files from this folder (recursively)
        loader = DirectoryLoader(
            folder,
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs=text_loader_kwargs,
        )

        # Load all markdown files in this folder into a list of Documents
        folder_docs = loader.load()

        # Attach metadata to each document so later we know its origin/type
        for doc in folder_docs:
            doc.metadata["doc_type"] = doc_type
            documents.append(doc)

    return documents


def getChunks(documents):
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    return chunks
# --- Test run ---
if __name__ == "__main__":
    documents = load_documents()
    chunks=getChunks(documents)
    print(f"✅ Loaded {len(docs)} documents")
    #print(docs[0])
    for d in docs[:3]:  # show preview of first 3
        print("\n--- Document Preview ---")
        print("Source:", d.metadata.get("source", "N/A"))
        print("Doc type:", d.metadata.get("doc_type", "N/A"))
        print("Content preview:", d.page_content[:200])
