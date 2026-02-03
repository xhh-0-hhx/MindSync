import json
import random
import argparse
import datetime
import os
import sys

# Ensure we can import the validation logic from tests
# (assuming script is run from project root, so 'tests' is importable if __init__ exists or via sys.path)
# Alternatively, I will re-implement minimal validation/loading here to be standalone/robust
# since I can't easily rely on user env for cross-directory imports if not set up.
# Reusing the loading logic for safety.

SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "schemas", "raw_v1.1.json")

def load_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

# --- Generator Helpers ---

def get_timestamp(base_date, offset_minutes):
    dt = base_date + datetime.timedelta(minutes=offset_minutes)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

def generate_entry_id(index, prefix="evt_seed"):
    return f"{prefix}_{index:03d}"

EMOTIONS = ["anxious", "happy", "neutral", "sad", "frustrated", "excited"]
TOPICS = ["weather", "work", "relationships", "coding", "food"]

def generate_text(seed_val, length_range=(10, 50)):
    # Simple deterministic text generator
    random.seed(seed_val)
    length = random.randint(*length_range)
    words = []
    for _ in range(length):
        words.append(random.choice(EMOTIONS))
        words.append(random.choice(TOPICS))
        words.append("is")
        words.append("very")
    return " ".join(words) + "."

def generate_raw_entry(index, base_date):
    entry_type = random.choice(["journal", "chat"])
    ts = get_timestamp(base_date, index * 30) # 30 mins apart
    
    entry = {
        "entry_id": generate_entry_id(index),
        "schema_version": "raw_v1.1",
        "source": "seed_gen",
        "created_at": ts,
        "content_type": entry_type,
        "raw_text": "", # Filled below
        "normalized_text": "", # Filled below
    }

    if entry_type == "journal":
        text = f"Journal entry {index}. {generate_text(index)}"
        entry["raw_text"] = text
        entry["normalized_text"] = None # Allowed for journal in MVP (based on Schema)
        # However, schema says "anyOf [string, null]". Logic: 
        # "Journal entries: ... normalized_text may be null in MVP."
        # Let's set it to null or string.
        # Actually standard schema says "normalized_text" type is anyOf string/null.
        
    else: # chat
        entry["participants"] = ["User", "AI"]
        msgs = []
        for m in range(random.randint(2, 5)):
            msgs.append({
                "timestamp": get_timestamp(base_date, index * 30 + m),
                "speaker": random.choice(["User", "AI"]),
                "text": f"Message {m}: {generate_text(index+m)}"
            })
        entry["messages"] = msgs
        entry["raw_text"] = json.dumps(msgs) # Raw dump
        # Chat requires normalized_text string
        entry["normalized_text"] = "\n".join([f"{m['speaker']}: {m['text']}" for m in msgs])

    return entry

def main():
    parser = argparse.ArgumentParser(description="Generate MindSync Seed Data")
    parser.add_argument("--count", type=int, default=50, help="Number of entries to generate")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--output", type=str, default="seed_data.json", help="Output file path")
    
    args = parser.parse_args()
    
    random.seed(args.seed)
    
    print(f"Generating {args.count} entries with seed {args.seed}...")
    
    try:
        schema = load_schema()
        print("Schema loaded successfully.")
    except Exception as e:
        print(f"Error loading schema: {e}")
        sys.exit(1)

    base_date = datetime.datetime.now() - datetime.timedelta(days=30)
    entries = []
    
    for i in range(args.count):
        entry = generate_raw_entry(i, base_date)
        entries.append(entry)

    # Validate against schema if jsonschema is installed
    try:
        from jsonschema import validate
        print("Validating entries against schema...")
        for e in entries:
            validate(instance=e, schema=schema)
        print("All entries passed validation!")
    except ImportError:
        print("WARNING: jsonschema not installed. Skipping validation step.")
    except Exception as e:
        print(f"Validation failed: {e}")
        sys.exit(1)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2)
    
    print(f"Successfully wrote {len(entries)} entries to {args.output}")

if __name__ == "__main__":
    main()
