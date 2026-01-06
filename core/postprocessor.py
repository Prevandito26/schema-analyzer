"""
schema_analyzer.core.postprocessor
=================================

Postprocessor bertugas untuk:
- Mem-parse response mentah dari LLM
- Memvalidasi struktur minimal JSON
- Menggabungkan hasil semantic enrichment ke Schema internal

Phase 1 scope:
- Structural validation (bukan business validation)
- Aman jika LLM output tidak sempurna
- Tanpa SQL
- Tanpa user context
"""

from typing import Dict, Any
import json

from models.schema import Schema, Entity, Column


# ---------------------------------
# Public API
# ---------------------------------

def apply_llm_enrichment(
    schema: Schema,
    llm_response: Dict[str, Any],
) -> Schema:
    """
    Menggabungkan hasil semantic enrichment dari LLM
    ke Schema internal.
    """

    payload = _extract_llm_payload(llm_response)

    if not payload:
        # Jika LLM response tidak valid, kembalikan schema apa adanya
        return schema

    _apply_entities(schema, payload)
    return schema


# ---------------------------------
# Internal Helpers
# ---------------------------------

def _extract_llm_payload(llm_response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mengambil payload utama dari response OpenAI-compatible.
    """

    try:
        content = (
            llm_response
            .get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )

        if not content:
            return {}

        return _safe_json_parse(content)

    except Exception:
        return {}


def _safe_json_parse(text: str) -> Dict[str, Any]:
    """
    Parsing JSON dengan aman.
    """

    try:
        return json.loads(text)
    except Exception:
        return {}


def _apply_entities(schema: Schema, payload: Dict[str, Any]) -> None:
    """
    Terapkan semantic enrichment ke entity & kolom.
    """

    entities_payload = payload.get("entities")

    if not isinstance(entities_payload, list):
        return

    entity_map = {e.name: e for e in schema.entities}

    for entity_data in entities_payload:
        entity_name = entity_data.get("name")
        if entity_name not in entity_map:
            continue

        _apply_columns(entity_map[entity_name], entity_data)


def _apply_columns(entity: Entity, entity_data: Dict[str, Any]) -> None:
    """
    Terapkan enrichment ke kolom entity.
    """

    columns_payload = entity_data.get("columns")

    if not isinstance(columns_payload, list):
        return

    column_map = {c.name: c for c in entity.columns}

    for col_data in columns_payload:
        col_name = col_data.get("name")
        if col_name not in column_map:
            continue

        column = column_map[col_name]

        semantic = col_data.get("semantic")
        confidence = col_data.get("confidence")

        if isinstance(semantic, str):
            column.semantic = semantic

        if isinstance(confidence, (int, float)):
            column.confidence = float(confidence)
