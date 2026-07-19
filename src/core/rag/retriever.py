"""Role-filtered retriever — RBAC enforcement at the retrieval layer.

Restricted content NEVER enters the retrieved-context list,
regardless of what the LLM does with it afterward.

This is the RAG equivalent of sql_guard: the LLM never even sees
documents the user's role shouldn't access.

Usage:
    from core.rag.retriever import RoleFilteredRetriever
    from core.rag.vectorstore import get_vectorstore

    retriever = RoleFilteredRetriever(
        vectorstore=get_vectorstore(),
        role="junior_staff",
        k=5,
    )
    docs = retriever.invoke("What is the overtime policy?")
    # Will only return docs where "junior_staff" is in allowed_roles

    # Also works as a LangChain Runnable in a chain:
    from langchain_core.prompts import ChatPromptTemplate
    chain = retriever | prompt | llm
"""

from __future__ import annotations

import logging
from typing import Any

from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.vectorstores import VectorStore
from pydantic import Field

logger = logging.getLogger("core.rag")

# Chroma's filter syntax for checking if a value is in a list field
# We store allowed_roles as a list; Chroma supports $contains for this
_CHROMA_CONTAINS_OP = "$contains"


class RoleFilteredRetriever(BaseRetriever):
    """A retriever that enforces role-based access at the vector store level.

    For each query, it builds a metadata filter on ``allowed_roles`` so that
    only documents the caller's role is permitted to see are ever returned.

    Attributes:
        vectorstore: The underlying VectorStore (Chroma or Pinecone).
        role: The caller's role string (e.g. "manager", "junior_staff").
        k: Number of documents to return per query.
        score_threshold: Optional minimum similarity score (0.0–1.0).
                         Only applied when using similarity_search_with_score.
    """

    vectorstore: VectorStore
    role: str
    k: int = Field(default=5, ge=1, le=20)
    score_threshold: float | None = None

    model_config = {"arbitrary_types_allowed": True}

    def _build_filter(self) -> dict[str, Any]:
        """Build the metadata filter for the current role.

        Chroma uses: {"allowed_roles": {"$contains": "manager"}}
        Pinecone uses: {"allowed_roles": {"$in": ["manager"]}}

        The Chroma filter works because allowed_roles is stored as a
        comma-separated string in Chroma metadata (lists get serialised).
        We rely on $contains for substring matching on the serialised form.
        """
        return {
            "allowed_roles": {_CHROMA_CONTAINS_OP: self.role}
        }

    def _get_relevant_documents(
        self,
        query: str,
        *,
        run_manager: CallbackManagerForRetrieverRun,
    ) -> list[Document]:
        """Retrieve role-filtered documents for a query.

        Logs the role and result count at INFO level so log tails
        show who retrieved what (traceability without content logging).
        """
        filter_dict = self._build_filter()

        try:
            docs = self.vectorstore.similarity_search(
                query,
                k=self.k,
                filter=filter_dict,
            )
        except Exception as e:
            logger.error(
                "Retrieval failed for role='%s', query='%.80s...': %s",
                self.role,
                query,
                e,
            )
            raise

        logger.info(
            "Retrieved %d docs | role='%s' | query='%.60s...'",
            len(docs),
            self.role,
            query,
        )

        return docs

    def get_relevant_documents_with_scores(
        self, query: str
    ) -> list[tuple[Document, float]]:
        """Retrieve documents with similarity scores (for eval pipelines).

        Not called by the standard LangChain chain — use this directly
        in retrieval evaluation scripts.
        """
        filter_dict = self._build_filter()
        results = self.vectorstore.similarity_search_with_score(
            query,
            k=self.k,
            filter=filter_dict,
        )

        if self.score_threshold is not None:
            results = [(doc, score) for doc, score in results if score >= self.score_threshold]

        return results


def get_retriever(role: str, k: int = 5) -> RoleFilteredRetriever:
    """Convenience factory — builds a retriever for the given role.

    Usage:
        retriever = get_retriever(role="manager", k=5)
        docs = retriever.invoke("What are our payment terms?")
    """
    from core.rag.vectorstore import get_vectorstore

    return RoleFilteredRetriever(
        vectorstore=get_vectorstore(),
        role=role,
        k=k,
    )
