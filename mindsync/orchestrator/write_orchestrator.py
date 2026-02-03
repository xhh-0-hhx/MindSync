import os
import uuid
import datetime
import json
import google.generativeai as genai
from dotenv import load_dotenv, find_dotenv
from mindsync.validation.schema_validate import validate_raw, validate_analysis

# Load .env file
load_dotenv(find_dotenv())

# --- Configuration ---
# In a real app, this might come from a config object.
# Using env var for API key.
API_KEY = os.environ.get("GOOGLE_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)

# MODEL_NAME global removed in favor of dynamic selection

def _generate_entry_id() -> str:
    """Generates a stable unique id."""
    return str(uuid.uuid4())

def _get_utc_now_iso() -> str:
    """Returns current UTC time in ISO 8601 format."""
    return datetime.datetime.utcnow().isoformat() + "Z"

def _clean_json_response(text: str) -> str:
    """
    Cleans markdown code blocks if present in LLM response.
    Gemini often returns ```json ... ```
    """
    text = text.strip()
    if text.startswith("```"):
        # Find first newline
        first_newline = text.find("\n")
        if first_newline != -1:
            # Remove first line (```json)
            text = text[first_newline+1:]
        # Remove last line if it is ```
        if text.endswith("```"):
            text = text[:-3]
    return text.strip()

def run_write(prompt_text: str) -> tuple[dict, dict]:
    """
    Orchestrates the write flow:
    1. Generate ID & Raw Entry (Python owned)
    2. Analyze with LLM
    3. Python Inject ID into Analysis
    4. Validate both
    """
    
    # 1. Python Ownership: ID & Metadata
    entry_id = _generate_entry_id()
    created_at = _get_utc_now_iso()
    
    # 2. Construct Raw Entry
    # Strictly following raw_v1.1.json
    raw_entry = {
        "entry_id": entry_id,
        "schema_version": "raw_v1.1",
        "source": "manual",
        "created_at": created_at,
        "content_type": "journal",
        "raw_text": prompt_text,
        "normalized_text": None  # Valid for content_type='journal' in MVP
    }
    
    # 3. Construct LLM Prompt
    # We do NOT include entry_id in the prompt to avoid LLM hallucinations or ownership confusion.
    # LLM goal: Pure analysis.
    system_instruction = """You are a psychological analysis engine for MindSync.
Your task is to analyze the user's journal entry and output a STRICT JSON object.

Output MUST correspond to the following schema structure (fields only):
{
    "mood_score": integer (-10 to 10),
    "primary_emotions": [string, string, ...],
    "risk_flag": boolean,
    "key_events": [string, ...],
    "cbt_suggestion": string
}

Constraints:
- strictly valid JSON.
- mood_score: -10 (severe distress) to +10 (ecstatic).
- risk_flag: true ONLY for explicit self-harm/suicide ideation or severe physiological depression.
- key_events: 1-5 short phrases.
- cbt_suggestion: 1 sentence reframing.
"""
    
    if not API_KEY:
        raise RuntimeError("GOOGLE_API_KEY not set.")

    # Determine primary model (Strict mode, no fallback)
    model_name = os.environ.get("GEMINI_MODEL", os.environ.get("MINDSYNC_GEMINI_MODEL", "gemini-1.5-flash"))
    
    print(f"[INFO] Using configured model: {model_name}")

    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(
            f"{system_instruction}\n\nUser Entry:\n{prompt_text}",
            generation_config=genai.types.GenerationConfig(
                temperature=0.0
            )
        )
        response_text = response.text
        print(f"[INFO] Success with model: {model_name}")
    except Exception as e:
        raise RuntimeError(f"LLM Generation Failed (Model: {model_name}): {e}")

    # 4. Parse & Clean
    try:
        cleaned_json_text = _clean_json_response(response_text)
        analysis_data = json.loads(cleaned_json_text)
    except json.JSONDecodeError:
        raise ValueError(f"LLM returned invalid JSON: {response_text}")
        
    # Normalize emotions to lowercase to pass strict schema validation
    if "primary_emotions" in analysis_data and isinstance(analysis_data["primary_emotions"], list):
        analysis_data["primary_emotions"] = [
            str(e).lower() for e in analysis_data["primary_emotions"] 
            if isinstance(e, str)
        ]
        
    # 5. ID Injection (Python owned)
    # We must inject entry_id and schema_version to match analysis_v1.1.json
    analysis_data["entry_id"] = entry_id
    analysis_data["schema_version"] = "analysis_v1.1"
    
    # 6. Schema Gate
    # Fail fast if invalid
    try:
        validate_raw(raw_entry)
        validate_analysis(analysis_data)
    except Exception as e:
        # Re-raise with context
        raise ValueError(f"Schema Validation Failed: {e}")
        
    return raw_entry, analysis_data
