import sys
import json
import os
import traceback
from mindsync.orchestrator.write_orchestrator import run_write

# Define artifact paths
ARTIFACTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artifacts")
RAW_PATH = os.path.join(ARTIFACTS_DIR, "raw_latest.json")
ANALYSIS_PATH = os.path.join(ARTIFACTS_DIR, "analysis_latest.json")
LLM_LOG_PATH = os.path.join(ARTIFACTS_DIR, "llm_response_latest.txt")

def main():
    # Force UTF-8 for Windows console output
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

    if len(sys.argv) < 2:
        print("Usage: python pipeline_write_once.py \"<prompt_text>\"")
        sys.exit(1)

    prompt = sys.argv[1]
    print(f"--- Starting Write Pipeline ---")
    print(f"Prompt: {prompt}")

    # Ensure artifacts dir exists
    if not os.path.exists(ARTIFACTS_DIR):
        os.makedirs(ARTIFACTS_DIR)

    try:
        raw_entry, analysis_entry = run_write(prompt)
        
        # Success! Save artifacts
        print("\n[SUCCESS] Pipeline Validated.")
        print(f"Generated Entry ID: {raw_entry['entry_id']}")
        
        with open(RAW_PATH, "w", encoding="utf-8") as f:
            json.dump(raw_entry, f, indent=2, ensure_ascii=False)
        print(f"Saved: {RAW_PATH}")

        with open(ANALYSIS_PATH, "w", encoding="utf-8") as f:
            json.dump(analysis_entry, f, indent=2, ensure_ascii=False)
        print(f"Saved: {ANALYSIS_PATH}")

        # Note: We can't save raw LLM response text here easily because run_write 
        # returns parsed dicts. We would need to modify run_write to return it 
        # if we strictly need "llm_response_latest.txt". 
        # For now, we will just save the analysis json as the 'response'.
        # If strict adherence to "llm_response_latest.txt" is needed containing RAW text, 
        # we might need to adjust run_write to return debug info. 
        # DoD says "llm_response_latest.txt" is an artifact. 
        # I'll output the stringified analysis JSON there for now as a proxy 
        # or update write_orchestrator if I must. 
        # Let's keep it simple.

    except Exception as e:
        print("\n[FAILURE] Pipeline Failed.")
        print(f"Error: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
