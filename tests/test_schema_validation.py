import json
import os
import pytest
from jsonschema import validate, ValidationError

# --- Helpers ---

SCHEMA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "schemas")

def load_schema(filename):
    path = os.path.join(SCHEMA_DIR, filename)
    if not os.path.exists(path):
        pytest.fail(f"Schema file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

@pytest.fixture(scope="session")
def raw_schema():
    return load_schema("raw_v1.1.json")

@pytest.fixture(scope="session")
def analysis_schema():
    return load_schema("analysis_v1.1.json")

# --- Raw Schema Tests ---

def test_raw_valid_journal(raw_schema):
    data = {
        "entry_id": "evt_20231024_001",
        "schema_version": "raw_v1.1",
        "source": "manual",
        "created_at": "2023-10-24T12:00:00Z",
        "content_type": "journal",
        "raw_text": "Today I felt a bit anxious.",
        "normalized_text": "Today I felt a bit anxious."
    }
    # Should not raise
    validate(instance=data, schema=raw_schema)

def test_raw_valid_chat(raw_schema):
    data = {
        "entry_id": "evt_chat_005",
        "schema_version": "raw_v1.1",
        "source": "wechat",
        "created_at": "2023-10-24T14:30:00Z",
        "content_type": "chat",
        "raw_text": "Full dump content...",
        "normalized_text": "Merged text content",
        "participants": ["Alice", "Bob"],
        "messages": [
            {"timestamp": "2023-10-24T14:30:00Z", "speaker": "Alice", "text": "Hi"},
            {"timestamp": "2023-10-24T14:31:00Z", "speaker": "Bob", "text": "Hello"}
        ]
    }
    validate(instance=data, schema=raw_schema)

def test_raw_invalid_missing_field(raw_schema):
    data = {
        "entry_id": "evt_invalid_01",
        # Missing schema_version
        "source": "manual",
        "created_at": "2023-10-24T12:00:00Z",
        "content_type": "journal",
        "raw_text": "text",
        "normalized_text": "text"
    }
    with pytest.raises(ValidationError) as exc:
        validate(instance=data, schema=raw_schema)
    assert "'schema_version' is a required property" in str(exc.value)

def test_raw_invalid_enum(raw_schema):
    data = {
        "entry_id": "evt_invalid_02",
        "schema_version": "raw_v1.1",
        "source": "manual",
        "created_at": "2023-10-24T12:00:00Z",
        "content_type": "blogpost", # Invalid
        "raw_text": "text",
        "normalized_text": "text"
    }
    with pytest.raises(ValidationError) as exc:
        validate(instance=data, schema=raw_schema)
    assert "is not one of ['journal', 'chat']" in str(exc.value)

def test_raw_chat_missing_messages(raw_schema):
    data = {
        "entry_id": "evt_chat_fail",
        "schema_version": "raw_v1.1",
        "source": "wechat",
        "created_at": "2023-10-24T14:30:00Z",
        "content_type": "chat",
        "raw_text": "dump",
        "normalized_text": "merged",
        "participants": ["Alice"],
        # Missing messages
    }
    with pytest.raises(ValidationError):
        validate(instance=data, schema=raw_schema)

# --- Analysis Schema Tests ---

def test_analysis_valid_normal(analysis_schema):
    data = {
        "entry_id": "evt_20231024_001",
        "schema_version": "analysis_v1.1",
        "mood_score": 5,
        "primary_emotions": ["joy", "gratitude"],
        "risk_flag": False,
        "key_events": ["Went to park", "Saw a dog"],
        "cbt_suggestion": "Keep enjoying small moments."
    }
    validate(instance=data, schema=analysis_schema)

def test_analysis_valid_risk(analysis_schema):
    data = {
        "entry_id": "evt_risk_001",
        "schema_version": "analysis_v1.1",
        "mood_score": -9,
        "primary_emotions": ["despair", "hopelessness"],
        "risk_flag": True,
        "key_events": ["Felt worthless"],
        "cbt_suggestion": "Crisis resources..."
    }
    validate(instance=data, schema=analysis_schema)

def test_analysis_invalid_mood_range(analysis_schema):
    data = {
        "entry_id": "evt_bad_mood",
        "schema_version": "analysis_v1.1",
        "mood_score": -15, # Invalid < -10
        "primary_emotions": ["sadness"],
        "risk_flag": False,
        "key_events": ["Sad day"],
        "cbt_suggestion": "Reframing..."
    }
    with pytest.raises(ValidationError) as exc:
        validate(instance=data, schema=analysis_schema)
    assert "-15 is less than the minimum of -10" in str(exc.value)

def test_analysis_invalid_emotion_pattern(analysis_schema):
    data = {
        "entry_id": "evt_bad_emo",
        "schema_version": "analysis_v1.1",
        "mood_score": 0,
        "primary_emotions": ["Happy"], # Invalid Uppercase
        "risk_flag": False,
        "key_events": ["Nothing"],
        "cbt_suggestion": "N/A"
    }
    with pytest.raises(ValidationError) as exc:
        validate(instance=data, schema=analysis_schema)
    assert "does not match" in str(exc.value)

if __name__ == "__main__":
    print("Running tests manually via pytest...")
    pytest.main([__file__])
