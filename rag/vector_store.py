import json
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from config import KNOWLEDGE_DIR, FAISS_INDEX_PATH

def load_data():
    """Load mock JSON data and convert to LangChain Documents."""
    diseases_file = KNOWLEDGE_DIR / "diseases.json"
    
    with open(diseases_file, "r") as f:
        diseases_data = json.load(f)
        
    documents = []
    for d in diseases_data:
        text = f"Disease: {d['disease']}\nSymptoms: {', '.join(d['symptoms'])}\nRisk Factors: {', '.join(d['risk_factors'])}\nDescription: {d['description']}"
        meta = {"disease": d['disease']}
        documents.append(Document(page_content=text, metadata=meta))
        
    return documents

def build_vector_store():
    """Build and save FAISS index locally."""
    # Using local embeddings to avoid OpenRouter embedding limitations or costs
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    documents = load_data()
    
    vector_store = FAISS.from_documents(documents, embeddings)
    vector_store.save_local(str(FAISS_INDEX_PATH))
    print(f"Vector store successfully saved to {FAISS_INDEX_PATH}")
    return vector_store

def get_vector_store():
    """Load existing FAISS index or build a new one if it doesn't exist."""
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    index_file = FAISS_INDEX_PATH / "index.faiss"
    if index_file.exists():
        vector_store = FAISS.load_local(str(FAISS_INDEX_PATH), embeddings, allow_dangerous_deserialization=True)
    else:
        vector_store = build_vector_store()
        
    return vector_store

if __name__ == "__main__":
    build_vector_store()
