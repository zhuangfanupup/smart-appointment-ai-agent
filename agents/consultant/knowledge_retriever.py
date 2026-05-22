from __future__ import annotations

from typing import Any, Dict, List
import logging

from services.knowledge_service import KnowledgeService

logger = logging.getLogger(__name__)


class KnowledgeRetriever:
    """Retrieves relevant knowledge documents for consultation requests."""

    def __init__(self):
        self.knowledge_service = KnowledgeService()
        self.kb_initialized = False

    async def initialize(self):
        if not self.kb_initialized:
            await self.knowledge_service.initialize()
            self.kb_initialized = True
            logger.info("Consultant knowledge service initialized")

    async def search_knowledge(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if not self.kb_initialized:
            await self.initialize()

        relevant_docs = await self.knowledge_service.search(query, top_k=top_k)
        self._log_search_results(query, relevant_docs)
        return relevant_docs or []

    def _log_search_results(self, query: str, relevant_docs: List[Dict[str, Any]]):
        if relevant_docs:
            logger.info("Knowledge search results for query %r: %s", query, len(relevant_docs))
            for index, doc in enumerate(relevant_docs, 1):
                logger.debug(
                    "%s. [score=%s] [category=%s] %s",
                    index,
                    f"{doc.get('score', 0):.3f}",
                    doc.get("category", "unknown"),
                    (doc.get("content") or "")[:80],
                )
        else:
            logger.info("Knowledge search found no results for query %r", query)
