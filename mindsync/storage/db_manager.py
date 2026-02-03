import chromadb
from chromadb.config import Settings
import json
import os

class MindSyncStorage:
    def __init__(self, persist_dir="chroma_db", collection_name="mindsync_raw"):
        """
        Initialize ChromaDB client and collection.
        For Stage 1, we use a simple local persistent client.
        """
        # Ensure absolute path for persistence to avoid CWD ambiguity
        if not os.path.isabs(persist_dir):
            persist_dir = os.path.join(os.getcwd(), persist_dir)
            
        self.client = chromadb.PersistentClient(path=persist_dir)
        
        # Get or create collection
        # We use the default embedding function for now (all-MiniLM-L6-v2) 
        # or we could set None if we strictly didn't want embeddings yet, 
        # but Chroma requires *some* embedding strategy for 'documents'.
        # Since we are focusing on storage, default is fine.
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def store_entry(self, entry):
        """
        Store a raw_v1.1 entry into ChromaDB.
        
        Mapping Strategy:
        - id -> entry_id
        - document -> raw_text (or normalized_text if available/preferred)
        - metadata -> flattened other fields
        """
        entry_id = entry["entry_id"]
        
        # Decide what goes into 'document'. 
        # For chat, raw_text is JSON, normalized_text is 'string'.
        # For journal, raw_text is content, normalized_text might be None.
        # We will prefer normalized_text if present, else raw_text for the 'document' content default.
        # BUT, the requirement is "Read back ... confirm aligned exactly".
        # So we must store ALL fields in metadata if we want to reconstruct perfectly,
        # OR we rely on 'document' holding the main text.
        
        # Let's verify what we store.
        # We will serialize list/complex fields to string for metadata storage
        # because ChromaDB metadata values must be str, int, float, or bool.
        
        metadata = {
            "schema_version": entry["schema_version"],
            "source": entry["source"],
            "created_at": entry["created_at"],
            "content_type": entry["content_type"],
            # Store originally nullable/complex fields as JSON strings if needed, or separate fields
        }
        
        # Handle complex fields for metadata
        if "participants" in entry:
            metadata["participants"] = json.dumps(entry["participants"])
        if "messages" in entry:
            # Messages can be large, but for MVP storage verification we store specific fields
            # Actually, 'raw_text' for chat is the JSON dump of messages sometimes.
            # Let's store 'messages' as a JSON string in metadata to ensure full round-trip if needed,
            # though it duplicates 'document' content potentially.
            # Efficient RAG usually doesn't store full massive JSON in metadata, but for MVP/Deep Storage goals:
            metadata["messages"] = json.dumps(entry["messages"])
            
        # Handle normalized_text (can be null)
        if entry.get("normalized_text"):
             metadata["normalized_text"] = entry["normalized_text"]
        else:
             metadata["normalized_text"] = "" # Sentinel for None? Or just don't store?
             
        # For the main 'document' payload (used for embedding):
        # We use normalized_text if available (it's embedding-friendly), else raw_text.
        doc_content = entry.get("normalized_text")
        if not doc_content:
            doc_content = entry["raw_text"]
            
        # Also store raw_text in metadata to ensure we can fully reconstruct if 'document' is modified?
        # Or we consider 'document' == raw_text/normalized_text.
        # To be safe and compliant with "no missing fields", let's store `raw_text` in metadata 
        # explicitly if it differs from `document` or just always to be safe as "Deep Storage".
        metadata["raw_text"] = entry["raw_text"]

        self.collection.add(
            documents=[doc_content],
            metadatas=[metadata],
            ids=[entry_id]
        )

    def get_entry(self, entry_id):
        """
        Retrieve an entry by ID and reconstruct the raw dictionary.
        """
        result = self.collection.get(ids=[entry_id])
        
        if not result["ids"]:
            return None
            
        # Reconstruct dict
        metadata = result["metadatas"][0]
        # document = result["documents"][0] # We already stored raw_text in metadata for safety
        
        entry = {
            "entry_id": result["ids"][0],
            "schema_version": metadata["schema_version"],
            "source": metadata["source"],
            "created_at": metadata["created_at"],
            "content_type": metadata["content_type"],
            "raw_text": metadata["raw_text"]
        }
        
        # Rehydrate complex fields
        if "participants" in metadata:
            entry["participants"] = json.loads(metadata["participants"])
        if "messages" in metadata:
            entry["messages"] = json.loads(metadata["messages"])
            
        # Rehydrate normalized_text
        if "normalized_text" in metadata:
            val = metadata["normalized_text"]
            entry["normalized_text"] = val if val != "" else None
        else:
            entry["normalized_text"] = None
            
        return entry

    def count(self):
        return self.collection.count()
