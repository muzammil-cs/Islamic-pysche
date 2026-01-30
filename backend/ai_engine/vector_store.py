import os
import logging
import json

logger = logging.getLogger(__name__)

try:
    import chromadb
    from chromadb.utils import embedding_functions
    import sentence_transformers # Explicit check
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning("ChromaDB or SentenceTransformers not found. VectorStore starting in FALLBACK mode.")

# Global singleton for embedding function to prevent re-loading weights
_GLOBAL_EMBEDDING_FN = None

class VectorStore:
    def __init__(self, collection_name="islamic_knowledge"):
        global _GLOBAL_EMBEDDING_FN
        
        self.collection_name = collection_name
        self.fallback_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
            'data', 'vector_store_fallback.json'
        )

        if CHROMA_AVAILABLE:
            # Persist data in a local directory to avoid /tmp permission issues
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            persist_path = os.path.join(base_dir, "chroma_db_local")
            self.client = chromadb.PersistentClient(path=persist_path)
            
            # Initialize embedding function only once
            if _GLOBAL_EMBEDDING_FN is None:
                logger.info("Initializing SentenceTransformer Embedding Function (This should happen once)...")
                _GLOBAL_EMBEDDING_FN = embedding_functions.SentenceTransformerEmbeddingFunction(
                    model_name="all-MiniLM-L6-v2"
                )
            self.embedding_fn = _GLOBAL_EMBEDDING_FN
            
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                embedding_function=self.embedding_fn
            )
        else:
            self.client = None
            self.collection = None
            self._ensure_fallback_file()

    def _ensure_fallback_file(self):
        """Ensure fallback JSON file exists."""
        if not os.path.exists(self.fallback_file):
            with open(self.fallback_file, 'w') as f:
                json.dump([], f)

    def _load_fallback_data(self):
        """Load data from JSON fallback file."""
        try:
            with open(self.fallback_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_fallback_data(self, data):
        """Save data to JSON fallback file."""
        with open(self.fallback_file, 'w') as f:
            json.dump(data, f, indent=2)

    def add_texts(self, texts, metadatas, ids):
        """
        Add texts to the vector store (or fallback JSON).
        """
        if CHROMA_AVAILABLE:
            try:
                batch_size = 5000
                total = len(texts)
                for i in range(0, total, batch_size):
                    batch_texts = texts[i:i+batch_size]
                    batch_metadatas = metadatas[i:i+batch_size]
                    batch_ids = ids[i:i+batch_size]
                    
                    self.collection.upsert(
                        documents=batch_texts,
                        metadatas=batch_metadatas,
                        ids=batch_ids
                    )
                    logger.info(f"Added batch {i}-{i+len(batch_texts)}/{total} documents to ChromaDB.")
            except Exception as e:
                logger.error(f"Error adding texts to ChromaDB: {e}")
                raise
        else:
            # Fallback Mode: Append to JSON
            current_data = self._load_fallback_data()
            new_entries = []
            for t, m, i in zip(texts, metadatas, ids):
                new_entries.append({
                    "id": i,
                    "text": t,
                    "metadata": m
                })
            
            # Simple deduplication based on ID
            existing_ids = {entry['id'] for entry in current_data}
            for entry in new_entries:
                if entry['id'] not in existing_ids:
                    current_data.append(entry)
            
            self._save_fallback_data(current_data)
            logger.info(f"Added {len(texts)} documents to Fallback JSON.")



    def similarity_search(self, query, k=3, domain=None, filter=None):
        """
        Search for similar documents (ChromaDB or Keyword Fallback).
        Returns list of dicts with 'text' and 'metadata'.
        """
        if CHROMA_AVAILABLE:
            try:
                if filter:
                    where_clause = filter
                elif domain:
                    where_clause = {"domain": domain}
                else:
                    where_clause = None
                
                results = self.collection.query(
                    query_texts=[query],
                    n_results=k,
                    where=where_clause
                )
                
                # Unpack results
                documents = []
                if results['documents']:
                    for i, doc_text in enumerate(results['documents'][0]):
                        meta = results['metadatas'][0][i]
                        documents.append({
                            "text": doc_text,
                            "metadata": meta,
                            "source": meta.get("source", "Unknown")
                        }) # ID: {results['ids'][0][i]}
                        
                    # Debug Logs
                    ids = results['ids'][0] if results['ids'] else []
                    sources = [d['source'] for d in documents]
                    domains = [d['metadata'].get('domain', 'N/A') for d in documents]
                    logger.info(f"RAG Retrieval: Query='{query}' | Domain Filter='{domain}'")
                    logger.info(f"Retrieved {len(documents)} chunks. IDs: {ids}")
                    logger.info(f"Sources: {sources}")
                    logger.info(f"Domains: {domains}")

                return documents
            except Exception as e:
                logger.error(f"Error searching ChromaDB: {e}")
                return []
        else:
            # Fallback Mode: Keyword Search
            logger.info("Performing Fallback Keyword Search")
            data = self._load_fallback_data()
            query_terms = query.lower().split()
            
            scored_docs = []
            for doc in data:
                text = doc.get('text', '').lower()
                metadata = doc.get('metadata', {})
                topic = metadata.get('topic', '').lower()
                
                score = 0
                # Simple scoring: count keyword matches in text and topic
                for term in query_terms:
                    if term in text:
                        score += 1
                    if term in topic:
                        score += 2 # Boost topic matches
                
                if score > 0:
                    scored_docs.append((score, doc))
            
            # Sort by score descending and take top k
            scored_docs.sort(key=lambda x: x[0], reverse=True)
            top_k = scored_docs[:k]
            
            documents = []
            for score, doc in top_k:
                documents.append({
                    "text": doc['text'],
                    "metadata": doc['metadata'],
                    "source": doc['metadata'].get("source", "Unknown")
                })
            
            return documents
