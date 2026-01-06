"""
schema_analyzer.core.contract_builder
====================================

Contract Builder bertugas untuk mengubah Schema internal
(yang sudah melalui normalizer + LLM enrichment)
menjadi **Schema Intelligence Contract v1** (JSON-ready).

Phase 1 scope:
- Mapping struktur ke output contract
- Menjaga konsistensi dan versioning
- TANPA logic bisnis
- TANPA query planning
- TANPA akses database
"""

from typing import Dict, Any, List
from datetime import datetime

from models.schema import Schema, Entity, Column


CONTRACT_VERSION = "1.0"


# ---------------------------------
# Public API
# ---------------------------------

def build_contract(
    schema: Schema,
    schema_id: str,
    llm_model: str,
    embedding_model: str | None = None,
) -> Dict[str, Any]:
    """
    Membangun Schema Intelligence Contract v1.

    Parameters
    ----------
    schema : Schema
        Schema internal yang sudah diperkaya semantic.
    schema_id : str
        Identifier unik schema (stable).
    llm_model : str
        Nama model LLM yang digunakan.
    embedding_model : str, optional
        Model embedding / reranker (jika ada).

    Returns
    -------
    Dict[str, Any]
        Schema Intelligence Contract (JSON-ready).
    """

    return {
        "contract_version": CONTRACT_VERSION,
        "schema_id": schema_id,
        "source": _build_source(schema),
        "entities": _build_entities(schema.entities),
        "relationships": [],  # Phase 1: belum diisi
        "semantic_index": _build_semantic_index(schema.entities),
        "metrics_catalog": [],  # Phase 1: kandidat belum dibangun
        "metadata": _build_metadata(llm_model, embedding_model),
    }


# ---------------------------------
# Builders
# ---------------------------------

def _build_source(schema: Schema) -> Dict[str, Any]:
    return {
        "type": schema.source_type,
        "name": schema.source_name,
        "scope": "metadata_only",
        "extracted_at": _utc_now(),
    }


def _build_entities(entities: List[Entity]) -> List[Dict[str, Any]]:
    result = []

    for entity in entities:
        result.append({
            "entity_id": entity.name,
            "entity_type": entity.entity_type,
            "description": None,
            "columns": _build_columns(entity.columns),
        })

    return result


def _build_columns(columns: List[Column]) -> List[Dict[str, Any]]:
    result = []

    for col in columns:
        result.append({
            "column_id": col.name,
            "data_type": col.data_type,
            "nullable": col.nullable,
            "role": col.role,
            "semantic": col.semantic,
            "confidence": col.confidence,
            "derived": False,
            "tags": [],
        })

    return result


def _build_semantic_index(entities: List[Entity]) -> Dict[str, Any]:
    """
    Membuat index semantic sederhana:
    semantic_term -> list of (entity, column)
    """

    index: Dict[str, list] = {}

    for entity in entities:
        for col in entity.columns:
            if not col.semantic:
                continue

            key = col.semantic.lower()

            index.setdefault(key, []).append({
                "entity": entity.name,
                "column": col.name,
                "confidence": col.confidence,
            })

    return index


def _build_metadata(
    llm_model: str,
    embedding_model: str | None,
) -> Dict[str, Any]:
    return {
        "generated_by": "schema-analyzer-p1",
        "llm_model": llm_model,
        "embedding_model": embedding_model,
        "rules_version": "1.0",
        "created_at": _utc_now(),
    }


def _utc_now() -> str:
    return datetime.utcnow().isoformat() + "Z"
