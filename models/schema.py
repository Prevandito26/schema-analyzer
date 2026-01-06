"""
schema_analyzer.models.schema
=============================

Model internal untuk merepresentasikan schema yang sudah dinormalisasi
secara struktur, namun **belum diperkaya secara semantic**.

Model di file ini:
- Digunakan oleh normalizer
- Digunakan oleh rule-based classifier
- Menjadi input untuk LLM prompt builder

File ini TIDAK:
- Mengandung logic database
- Mengandung logic AI
- Bergantung pada format output contract
"""

from typing import List, Optional
from dataclasses import dataclass, field


# ---------------------------
# Column
# ---------------------------

@dataclass
class Column:
    """
    Representasi kolom setelah normalisasi struktur.
    """

    name: str
    data_type: str
    nullable: bool

    # hasil rule-based (boleh None)
    role: Optional[str] = None  # identifier | dimension | metric | date
    default: Optional[str] = None

    # placeholder untuk tahap berikutnya
    semantic: Optional[str] = None
    confidence: Optional[float] = None


# ---------------------------
# Entity
# ---------------------------

@dataclass
class Entity:
    """
    Representasi entity (table / view / report) yang sudah distandarkan.
    """

    name: str
    entity_type: str  # table | view | sql_report | virtual
    columns: List[Column] = field(default_factory=list)


# ---------------------------
# Schema
# ---------------------------

@dataclass
class Schema:
    """
    Container utama schema internal (post-loader, pre-AI).
    """

    source_name: str
    source_type: str
    entities: List[Entity] = field(default_factory=list)
