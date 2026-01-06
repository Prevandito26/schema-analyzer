"""
schema_analyzer.core.prompt_builder
==================================

Prompt Builder bertugas untuk mengubah Schema internal (hasil normalizer)
menjadi prompt terstruktur yang siap dikirim ke LLM.

Phase 1 scope:
- HANYA membangun prompt
- TIDAK memanggil LLM
- TIDAK memproses response
- TIDAK mengandung logic bisnis

Prompt yang dihasilkan harus:
- Deterministic
- JSON-friendly
- Membatasi ruang improvisasi LLM
"""

from typing import Dict, Any

from models.schema import Schema, Entity, Column


# ---------------------------------
# Public API
# ---------------------------------

def build_schema_prompt(schema: Schema) -> Dict[str, Any]:
    """
    Membangun prompt untuk analisis semantic schema oleh LLM.

    Parameters
    ----------
    schema : Schema
        Schema internal hasil normalisasi.

    Returns
    -------
    Dict[str, Any]
        Struktur prompt yang siap dikirim ke LLM client.
        (Belum termasuk parameter model, temperature, dll)
    """

    system_prompt = _build_system_prompt()
    user_payload = _build_user_payload(schema)

    return {
        "system": system_prompt,
        "user": user_payload,
    }


# ---------------------------------
# Internal Builders
# ---------------------------------

def _build_system_prompt() -> str:
    """
    System prompt bersifat statis dan ketat.
    """

    return (
        "You are a data architect assistant.\n"
        "Your task is to analyze database schema metadata and enrich it "
        "with semantic meaning.\n\n"
        "Rules:\n"
        "- You MUST return valid JSON only.\n"
        "- Do NOT generate SQL queries.\n"
        "- Do NOT infer data values.\n"
        "- Do NOT change column or table names.\n"
        "- Do NOT add information that is not present in the input.\n"
        "- If uncertain, set confidence to a low value.\n"
    )


def _build_user_payload(schema: Schema) -> Dict[str, Any]:
    """
    Payload schema yang dikirim ke LLM.
    """

    return {
        "task": "schema_semantic_enrichment",
        "input_schema": _serialize_schema(schema),
        "expected_output": {
            "entities": [
                {
                    "name": "string",
                    "columns": [
                        {
                            "name": "string",
                            "semantic": "string",
                            "confidence": "float (0.0 - 1.0)"
                        }
                    ]
                }
            ]
        }
    }


def _serialize_schema(schema: Schema) -> Dict[str, Any]:
    """
    Mengubah Schema internal menjadi JSON-serializable object
    dengan informasi MINIMAL yang dibutuhkan LLM.
    """

    entities_payload = []

    for entity in schema.entities:
        entities_payload.append(_serialize_entity(entity))

    return {
        "source_name": schema.source_name,
        "source_type": schema.source_type,
        "entities": entities_payload,
    }


def _serialize_entity(entity: Entity) -> Dict[str, Any]:
    """
    Serialize satu entity.
    """

    return {
        "name": entity.name,
        "entity_type": entity.entity_type,
        "columns": [
            _serialize_column(col)
            for col in entity.columns
        ],
    }


def _serialize_column(column: Column) -> Dict[str, Any]:
    """
    Serialize satu kolom untuk prompt.
    """

    return {
        "name": column.name,
        "data_type": column.data_type,
        "nullable": column.nullable,
        "role_hint": column.role,
    }
