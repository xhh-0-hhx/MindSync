import json
import os
import sys

# Add project root to sys.path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mindsync.storage.db_manager import MindSyncStorage

SEED_FILE = "seed_data.json"

def main():
    if not os.path.exists(SEED_FILE):
        print(f"Error: {SEED_FILE} not found. Run generate_seed_data.py first.")
        sys.exit(1)
        
    print(f"Loading {SEED_FILE}...")
    with open(SEED_FILE, "r", encoding="utf-8") as f:
        seed_data = json.load(f)
        
    print(f"Initializing Storage...")
    try:
        db = MindSyncStorage(persist_dir="chroma_storage")
    except Exception as e:
        print(f"Failed to initialize ChromaDB: {e}")
        # If running in environment without chromadb, this will fail.
        sys.exit(1)
        
    print(f"Storing {len(seed_data)} entries...")
    for entry in seed_data:
        db.store_entry(entry)
        
    print(f"Total entries in DB: {db.count()}")
    
    # Verification
    print("Verifying random sample...")
    sample_entry = seed_data[0]
    fetched_entry = db.get_entry(sample_entry["entry_id"])
    
    if not fetched_entry:
        print(f"Error: Could not retrieve entry {sample_entry['entry_id']}")
        sys.exit(1)
        
    # Compare fields
    mismatches = []
    for key, val in sample_entry.items():
        fetched_val = fetched_entry.get(key)
        # Handle potential None vs "" differences or type conversions if any
        if fetched_val != val:
            # Special handling for normalized_text None vs "" if logic involved sentinel
            if key == "normalized_text" and val is None and fetched_val == "":
                 continue # Acceptable based on our storage logic
            mismatches.append(f"Key {key}: Expected {val!r}, got {fetched_val!r}")
            
    if mismatches:
        print("Verification Failed with mismatches:")
        for m in mismatches:
            print(m)
        sys.exit(1)
    else:
        print("Verification PASSED: Retrieved entry matches seed data exactly.")

if __name__ == "__main__":
    main()
