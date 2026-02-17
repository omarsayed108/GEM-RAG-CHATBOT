"""Enhanced Grand Egyptian Museum RAG Chatbot - Advanced Features."""

import os
import json
import logging
from typing import List, Tuple, Any, Generator, Optional, Dict
from dataclasses import dataclass, asdict
from datetime import datetime
from collections import Counter
import re

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("gem_rag_enhanced")
logging.getLogger("cohere.core.pydantic_utilities").setLevel(logging.ERROR)

DEFAULT_DATASET_FILENAME = "GEM_Comprehensive_Dataset.txt"
ANALYTICS_FILE = "analytics_log.jsonl"
COHERE_EMBED_DIM = 1024


@dataclass
class SourceDoc:
    text: str
    chunk_id: int
    score: float = 0.0
    section: str = ""


@dataclass
class QueryAnalytics:
    timestamp: str
    query: str
    query_language: str
    num_sources: int
    response_length: int
    processing_time: float
    user_feedback: Optional[str] = None


class AnalyticsTracker:
    """Track usage analytics and query patterns."""
    
    def __init__(self, log_file: str = ANALYTICS_FILE):
        self.log_file = log_file
        self.session_queries = []
    
    def log_query(self, analytics: QueryAnalytics):
        """Log query to JSONL file."""
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(analytics), ensure_ascii=False) + "\n")
            self.session_queries.append(analytics)
            logger.info(f"Analytics logged: {analytics.query[:50]}...")
        except Exception as e:
            logger.error(f"Failed to log analytics: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get session statistics."""
        if not self.session_queries:
            return {
                "total_queries": 0,
                "avg_response_time": 0,
                "languages": {},
                "popular_topics": []
            }
        
        total = len(self.session_queries)
        avg_time = sum(q.processing_time for q in self.session_queries) / total
        languages = Counter(q.query_language for q in self.session_queries)
        
        # Extract topics from queries
        topics = []
        for q in self.session_queries:
            topics.extend(self._extract_keywords(q.query))
        popular_topics = Counter(topics).most_common(5)
        
        return {
            "total_queries": total,
            "avg_response_time": round(avg_time, 2),
            "languages": dict(languages),
            "popular_topics": [t[0] for t in popular_topics]
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text."""
        # Simple keyword extraction - could be enhanced with NLP
        keywords = []
        common_words = {'what', 'when', 'where', 'how', 'is', 'are', 'the', 'a', 'an'}
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [w for w in words if len(w) > 3 and w not in common_words]
        return keywords[:5]


class EnhancedRAGSystem:
    """Enhanced RAG with hybrid retrieval, reranking, multilingual support, and analytics."""

    def __init__(
        self,
        dataset_path: str,
        chunk_size: int = 600,
        chunk_overlap: int = 100,
        enable_analytics: bool = True,
    ):
        if not os.path.isfile(dataset_path):
            raise FileNotFoundError(f"Dataset not found: {dataset_path}")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.retriever = None
        self._llm = None
        self._reranker = None
        self._splits = []
        self._response_cache = {}
        self.enable_analytics = enable_analytics
        self.analytics = AnalyticsTracker() if enable_analytics else None

        self._build(dataset_path)

    def _build(self, dataset_path: str) -> None:
        from langchain_community.document_loaders import TextLoader
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        from langchain_community.vectorstores import FAISS
        from langchain_cohere import CohereEmbeddings, ChatCohere, CohereRerank

        key = os.environ.get("COHERE_API_KEY", "").strip()
        if not key:
            raise ValueError("COHERE_API_KEY is required")

        # Load and split with section awareness
        loader = TextLoader(dataset_path, encoding="utf-8")
        docs = loader.load()
        logger.info("Loaded %d document(s) from %s", len(docs), dataset_path)

        # Enhanced splitter - respects dataset structure
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=[
                "\n===============================================================================\n",
                "\n------------\n",
                "\n\n",
                "\n",
                ". ",
                " ",
                ""
            ],
        )
        splits = splitter.split_documents(docs)
        
        # Add section metadata
        for i, split in enumerate(splits):
            section = self._extract_section(split.page_content)
            split.metadata['section'] = section
            split.metadata['chunk_id'] = i
        
        self._splits = splits
        logger.info("Split into %d chunks with section metadata", len(splits))

        # Build FAISS index
        embeddings = CohereEmbeddings(model="embed-english-v3.0")
        self.vectorstore = FAISS.from_documents(splits, embeddings)
        self.retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 8},  # Increased for reranking
        )
        logger.info("FAISS index built; retriever k=8")

        # Initialize reranker
        self._reranker = CohereRerank(model="rerank-english-v3.0", top_n=5)
        logger.info("Cohere Reranker initialized")

        # Initialize LLM with better parameters
        self._llm = ChatCohere(
            model="command-r-08-2024",
            temperature=0.3,  # Slightly higher for natural responses
            max_tokens=600,
        )
        
        # Enhanced multilingual prompt
        self._llm_prompt = """You are a knowledgeable guide at the Grand Egyptian Museum (GEM).

Context Information:
{context}

User Question: {question}

Instructions:
- Answer ONLY using the provided context
- Be conversational, helpful, and engaging
- If the question is in Arabic, respond in Arabic
- If the question is in English, respond in English
- If context doesn't contain the answer, say: "عفواً، لا تتوفر هذه المعلومة في قاعدة البيانات الحالية" (for Arabic) or "Sorry, this information is not available in the current database" (for English)
- Include specific details like prices, times, locations when available
- Be concise but comprehensive

Answer:"""
        
        logger.info("Enhanced RAG ready (Cohere embeddings + reranking + multilingual)")

    def _extract_section(self, text: str) -> str:
        """Extract section name from chunk."""
        lines = text.strip().split('\n')
        for line in lines[:5]:
            if 'SECTION' in line.upper():
                return line.strip()
        return "General Information"

    def _detect_language(self, text: str) -> str:
        """Simple language detection."""
        arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
        total_chars = len(re.findall(r'\w', text))
        
        if total_chars == 0:
            return "en"
        
        arabic_ratio = arabic_chars / total_chars
        return "ar" if arabic_ratio > 0.3 else "en"

    def _get_cache_key(self, query: str) -> str:
        """Generate cache key for query."""
        return query.lower().strip()

    def chat(self, query: str) -> Tuple[str, List[SourceDoc]]:
        """Enhanced chat with caching and analytics."""
        start_time = datetime.now()
        
        # Check cache
        cache_key = self._get_cache_key(query)
        if cache_key in self._response_cache:
            logger.info("Cache hit for query")
            cached = self._response_cache[cache_key]
            return cached['answer'], cached['sources']
        
        logger.info("Query: %s", query[:80] + ("..." if len(query) > 80 else ""))
        
        # Detect language
        query_lang = self._detect_language(query)
        logger.info(f"Detected language: {query_lang}")

        # Retrieval
        docs = self.retriever.invoke(query)
        logger.info("Initial retrieval: %d docs", len(docs))

        # Rerank
        reranked_docs = self._rerank_documents(query, docs)
        logger.info("After reranking: %d docs", len(reranked_docs))

        # Generate response
        context = "\n\n".join(d.page_content for d in reranked_docs)
        prompt = self._llm_prompt.format(context=context, question=query)

        from langchain_core.messages import HumanMessage
        msg = self._llm.invoke([HumanMessage(content=prompt)])
        answer = (getattr(msg, "content", None) or str(msg) or "").strip()
        logger.info("Answer: %d chars", len(answer))

        sources = self._wrap_sources(reranked_docs)
        
        # Cache result
        self._response_cache[cache_key] = {
            'answer': answer,
            'sources': sources
        }
        
        # Log analytics
        if self.enable_analytics:
            processing_time = (datetime.now() - start_time).total_seconds()
            analytics = QueryAnalytics(
                timestamp=datetime.now().isoformat(),
                query=query,
                query_language=query_lang,
                num_sources=len(sources),
                response_length=len(answer),
                processing_time=processing_time
            )
            self.analytics.log_query(analytics)

        return answer, sources

    def chat_stream(self, query: str) -> Tuple[Generator[str, None, None], List[SourceDoc]]:
        """Enhanced streaming chat."""
        start_time = datetime.now()
        
        # Check cache
        cache_key = self._get_cache_key(query)
        if cache_key in self._response_cache:
            cached = self._response_cache[cache_key]
            
            def _cached_stream():
                # Stream cached response word by word for smooth UX
                words = cached['answer'].split()
                for word in words:
                    yield word + " "
            
            return _cached_stream(), cached['sources']
        
        query_lang = self._detect_language(query)
        docs = self.retriever.invoke(query)
        reranked_docs = self._rerank_documents(query, docs)
        sources = self._wrap_sources(reranked_docs)
        
        context = "\n\n".join(d.page_content for d in reranked_docs)
        prompt = self._llm_prompt.format(context=context, question=query)

        collected_response = []
        
        def _stream() -> Generator[str, None, None]:
            from langchain_core.messages import HumanMessage
            for chunk in self._llm.stream([HumanMessage(content=prompt)]):
                c = getattr(chunk, "content", None) if chunk else None
                if c:
                    collected_response.append(c)
                    yield c
            
            # Cache and log after streaming completes
            full_response = "".join(collected_response)
            self._response_cache[cache_key] = {
                'answer': full_response,
                'sources': sources
            }
            
            if self.enable_analytics:
                processing_time = (datetime.now() - start_time).total_seconds()
                analytics = QueryAnalytics(
                    timestamp=datetime.now().isoformat(),
                    query=query,
                    query_language=query_lang,
                    num_sources=len(sources),
                    response_length=len(full_response),
                    processing_time=processing_time
                )
                self.analytics.log_query(analytics)

        return _stream(), sources

    def _rerank_documents(self, query: str, docs: List[Any]) -> List[Any]:
        """Rerank documents using Cohere Rerank."""
        if not docs:
            return docs
        
        try:
            # Prepare documents for reranking
            doc_texts = [d.page_content for d in docs]
            
            # Rerank
            reranked = self._reranker.compress_documents(
                documents=docs,
                query=query
            )
            
            return reranked
        except Exception as e:
            logger.error(f"Reranking failed: {e}, using original docs")
            return docs[:5]  # Fallback to top 5

    def _wrap_sources(self, docs: List[Any]) -> List[SourceDoc]:
        """Wrap documents with metadata."""
        sources = []
        for i, d in enumerate(docs):
            section = d.metadata.get('section', 'General')
            score = d.metadata.get('relevance_score', 0.0)
            sources.append(
                SourceDoc(
                    text=getattr(d, "page_content", str(d)),
                    chunk_id=d.metadata.get('chunk_id', i),
                    score=score,
                    section=section
                )
            )
        return sources

    def get_analytics_stats(self) -> Dict[str, Any]:
        """Get analytics statistics."""
        if not self.enable_analytics:
            return {"error": "Analytics not enabled"}
        return self.analytics.get_stats()

    def clear_cache(self):
        """Clear response cache."""
        self._response_cache.clear()
        logger.info("Response cache cleared")

    @property
    def chunks(self) -> List[Any]:
        return self._splits

    @property
    def cache_size(self) -> int:
        return len(self._response_cache)


def main() -> None:
    print("=" * 60)
    print("🏛️  Enhanced Grand Egyptian Museum RAG Chatbot")
    print("=" * 60)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(script_dir, DEFAULT_DATASET_FILENAME)
    
    rag = EnhancedRAGSystem(dataset_path)
    print(f"✅ Loaded {len(rag.chunks)} chunks")
    print("✅ Features: Reranking, Multilingual, Analytics, Caching")
    print()
    
    # Test queries
    test_queries = [
        "What are the opening hours?",
        "كم سعر التذكرة؟",  # Arabic: How much is the ticket?
        "Tell me about Tutankhamun",
    ]
    
    for q in test_queries:
        print(f"\nQ: {q}")
        answer, sources = rag.chat(q)
        print(f"A: {answer[:200]}...")
        print(f"Sources: {len(sources)}")
    
    # Show analytics
    print("\n" + "=" * 60)
    print("📊 Analytics Summary:")
    stats = rag.get_analytics_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n💡 Run: streamlit run gem_chatbot_enhanced_app.py")


if __name__ == "__main__":
    main()
