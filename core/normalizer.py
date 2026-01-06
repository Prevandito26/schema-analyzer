"""
schema_analyzer.core.normalizer
===============================

Schema Normalizer bertugas untuk mengubah representasi mentah (RawSchema)
menjadi schema internal yang terstruktur dan siap diproses lebih lanjut.

Phase 1 scope:
- Struktur + rule-based normalization
- Tanpa AI
- Tanpa akses database
- Tanpa semantic enrichment

Normalizer adalah jembatan antara:
RawSchema  ->  Schema (internal model)
"""

from typing import List

from core.loader import RawSchema, RawEntity, RawColumn
from models.schema import Schema, Entity, Column
from rules.column_rules import infer_column_role


# ---------------------------------
# Public API
# ---------------------------------

def normalize_schema(raw_schema: RawSchema) -> Schema:
    """
    Normalisasi RawSchema menjadi Schema internal.

    Parameters
    ----------
    raw_schema : RawSchema
        Schema mentah hasil loader.

    Returns
    -------
    Schema
        Schema internal yang sudah distandarkan secara struktur.
    """

    entities: List[Entity] = []

    for raw_entity in raw_schema.entities:
        entity = _normalize_entity(raw_entity)
        entities.append(entity)

    return Schema(
        source_name=raw_schema.source_name,
        source_type=raw_schema.source_type,
        entities=entities,
    )


# ---------------------------------
# Internal Helpers
# ---------------------------------

def _normalize_entity(raw_entity: RawEntity) -> Entity:
    """
    Normalisasi satu entity (table / view / report).
    """

    columns: List[Column] = []

    for raw_column in raw_entity.columns:
        column = _normalize_column(raw_column)
        columns.append(column)

    return Entity(
        name=_normalize_name(raw_entity.name),
        entity_type=raw_entity.entity_type,
        columns=columns,
    )


def _normalize_column(raw_column: RawColumn) -> Column:
    """
    Normalisasi satu kolom:
    - nama
    - tipe data
    - nullable
    - role awal (rule-based)
    """

    name = _normalize_name(raw_column.name)
    data_type = _normalize_data_type(raw_column.data_type)

    role = infer_column_role(
        column_name=name,
        data_type=data_type,
    )

    return Column(
        name=name,
        data_type=data_type,
        nullable=raw_column.nullable,
        default=raw_column.default,
        role=role,
    )


def _normalize_name(name: str) -> str:
    """
    Normalisasi nama entity / kolom.
    Saat ini:
    - lowercase
    - strip whitespace

    (Rule tambahan bisa ditambahkan nanti)
    """
    return name.strip().lower()


def _normalize_data_type(data_type: str) -> str:
    """
    Normalisasi tipe data ke bentuk canonical.
    """

    dt = data_type.lower()

    if dt in ("int", "integer", "bigint", "smallint"):
        return "int"

    if dt in ("numeric", "decimal", "float", "double", "real"):
        return "numeric"

    if dt in ("varchar", "char", "text", "string"):
        return "string"

    if dt in ("date",):
        return "date"

    if dt in ("timestamp", "datetime", "timestamptz"):
        return "datetime"

    if dt in ("bool", "boolean"):
        return "bool"

    return dt  # fallback: biarkan apa adanya
