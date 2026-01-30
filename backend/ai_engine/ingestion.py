import json
import os
import uuid
import logging
from .vector_store import VectorStore

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self):
        self.vector_store = VectorStore()

    def ingest_directory(self, data_dir):
        """
        Ingest ALL .json files found in data_dir recursively.
        """
        total_docs = 0
        logger.info(f"Starting ingestion for directory: {data_dir}")
        
        for root, dirs, files in os.walk(data_dir):
            for file in files:
                if file.endswith(".json") and not file.startswith("vector_store_fallback"):
                    file_path = os.path.join(root, file)
                    logger.info(f"Processing file: {file_path}")
                    count = self.process_file(file_path, root_dir=data_dir)
                    total_docs += count
        
        return total_docs

    def process_file(self, file_path, root_dir=None):
        """
        Read a single JSON file and ingest its content.
        Expected format: List of dicts.
        """
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                logger.warning(f"File {file_path} is not a list. Skipping.")
                return 0

            texts = []
            metadatas = []
            ids = []

            # Infer domain from directory structure
            # e.g. /data/psychology/file.json -> Domain: Psychology
            # e.g. /data/islamic/Quran/file.json -> Domain: Quran
            domain = "General"
            if root_dir:
                rel_path = os.path.relpath(os.path.dirname(file_path), root_dir)
                if rel_path != ".":
                    # Use the last folder name as the domain key
                    parts = rel_path.split(os.sep)
                    domain = parts[-1].title()

            for item in data:
                text = item.get("text")
                if not text:
                    continue
                
                # Construct metadata
                base_meta = item.get("metadata", {})
                if not isinstance(base_meta, dict):
                    base_meta = {}
                
                # Enforce strict source tags as per requirements
                # domain is Title Cased (e.g. Quran, Hadith, Psychology)
                # source must be lowercase: quran, hadith, psychology
                strict_source = domain.lower()
                
                original_source = item.get("source", "Unknown")
                
                meta = {
                    "source": strict_source, # REQUIRED: quran, hadith, psychology
                    "original_source": original_source, # Preserve citation/filename
                    "topic": item.get("topic", "General"),
                    "file": os.path.basename(file_path),
                    "domain": domain
                }
                # Merge existing metadata but don't blindly overwrite domain/source unless missing
                if "domain" in base_meta:
                    meta["domain"] = base_meta["domain"]
                
                meta.update(base_meta)
                
                # Ensure source is strictly set even if base_meta had something else (unless we trust base_meta more?)
                # Requirement implies strict tagging. Let's force it for the 'source' field but keep original in 'original_source'
                meta["source"] = strict_source

                texts.append(text)
                metadatas.append(meta)
                
                # Generate a stable ID
                # Use provided ID if available, otherwise hash text + source to avoid duplicates if re-ingesting without clearing (though we clear now)
                doc_id = item.get("id") or str(uuid.uuid5(uuid.NAMESPACE_DNS, text[:500] + meta.get('source', '')))
                ids.append(doc_id)

            if texts:
                self.vector_store.add_texts(texts, metadatas, ids)
                logger.info(f"Ingested {len(texts)} documents from {os.path.basename(file_path)} (Domain: {domain})")
                return len(texts)
            return 0
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            return 0
