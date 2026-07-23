import json
from pathlib import Path
from typing import Any

from jsonschema import validate


def load_schema(schema_name: str) -> dict[str, Any]:
    schema_path = Path(__file__).resolve().parent.parent / "data" / "schemas" / schema_name
    with schema_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_payload(payload: dict[str, Any], schema_name: str) -> None:
    schema = load_schema(schema_name)
    validate(instance=payload, schema=schema)


def load_json_data(file_name: str) -> dict[str, Any]:
    data_path = Path(__file__).resolve().parent.parent / "data" / file_name
    if not data_path.exists():
        return {}
    with data_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
