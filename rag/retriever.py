from rag.vector_store import get_vector_store

def retrieve_disease_knowledge(query: str, k: int = 3) -> str:
    """
    Retrieve knowledge from FAISS based on the query (e.g., patient symptoms).
    Returns a combined string of context.
    """
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(query)
    
    context = ""
    for doc in docs:
        context += f"{doc.page_content}\n\n"
        
    return context.strip()
