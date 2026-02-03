import json
import os
from jsonschema import validate, ValidationError

# Define paths to schemas relative to this file or project root
# Assuming this file is in mindsync/validation/
# Project root is ../../
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCHEMA_DIR = os.path.join(BASE_DIR, "docs", "schemas")

def _load_schema(filename):
    path = os.path.join(SCHEMA_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Schema file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

# Load schemas once at module level (or lazy load if preferred, but eager fail is good for MVP)
try:
    RAW_SCHEMA = _load_schema("raw_v1.1.json")
    ANALYSIS_SCHEMA = _load_schema("analysis_v1.1.json")
except FileNotFoundError as e:
    # Fallback for when running in different CWD, though strictly we should respect structure.
    # We will let it fail if schemas aren't found to ensure environment correctness.
    print(f"Warning: Could not load schemas: {e}")
    RAW_SCHEMA = None
    ANALYSIS_SCHEMA = None

def validate_raw(data: dict) -> None:
    """
    Validate a raw entry dictionary against raw_v1.1.json
    Raises jsonschema.ValidationError if invalid.
    """
    if RAW_SCHEMA is None:
        raise RuntimeError("Raw schema not loaded.")
    validate(instance=data, schema=RAW_SCHEMA)

def validate_analysis(data: dict) -> None:
    """
    Validate an analysis entry dictionary against analysis_v1.1.json
    Raises jsonschema.ValidationError if invalid.
    """
    if ANALYSIS_SCHEMA is None:
        raise RuntimeError("Analysis schema not loaded.")
    validate(instance=data, schema=ANALYSIS_SCHEMA)
