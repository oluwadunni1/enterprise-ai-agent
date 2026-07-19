"""RAG pipeline package for the Enterprise AI Agent.

Components:
    loaders    — Per-filetype document loading + metadata normalisation
    chunking   — Strategy-based text splitting (by doc_type)
    embeddings — BGE-M3 wrapper via langchain-huggingface
    vectorstore — Chroma / Pinecone factory, behind one interface
    retriever  — Role-filtered BaseRetriever (RBAC at retrieval layer)

Usage:
    from core.rag.retriever import RoleFilteredRetriever
    from core.rag.vectorstore import get_vectorstore

    retriever = RoleFilteredRetriever(
        vectorstore=get_vectorstore(),
        role="manager",
        k=5,
    )
    docs = retriever.invoke("What is the overtime policy?")
"""
