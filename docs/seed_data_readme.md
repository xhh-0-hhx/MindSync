# Seed Data Generation

Script: `generate_seed_data.py`

## Purpose
Generates deterministic synthetic data for MindSync development, conforming to `raw_v1.1.json` schema.

## Usage

```bash
# Default (50 entries, seed 42)
python generate_seed_data.py

# Custom usage
python generate_seed_data.py --count 100 --seed 123 --output my_data.json
```

## Dependencies
- `jsonschema` (optional but recommended for validation)
- Standard library (json, random, datetime, argparse)

## Output
JSON file containing an array of entry objects.
