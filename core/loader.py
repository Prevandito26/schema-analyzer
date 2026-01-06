"""
schema_analyzer.core.loader
===========================

Schema Loader bertugas untuk **mengambil metadata skema data** dari berbagai sumber
(database, view, atau SQL report) dan mengubahnya menjadi representasi mentah
(Raw Schema) yang **bebas dari logika AI dan bebas dari data row**.

Phase 1 scope:
- HANYA metadata (table, column, constraint)
- TIDAK melakukan SQL execution terhadap data
- TIDAK melakukan interpretasi semantic
- TIDAK bergantung pada LLM

Output dari loader akan diproses oleh:
- normalizer (rule-based)
- LLM (semantic enrichment)
- contract_builder (final output)

Loader harus bersifat:
- deterministic
- reproducible
- source-agnostic
"""

from typing import List, Optional


class RawColumn:
    """
    Representasi mentah sebuah kolom database.
    Belum ada semantic meaning di tahap ini.
    """

    def __init__(
        self,
        name: str,
        data_type: str,
        nullable: bool,
        default: Optional[str] = None,
    ):
        self.name = name
        self.data_type = data_type
        self.nullable = nullable
        self.default = default


class RawEntity:
    """
    Representasi mentah sebuah entity:
    table / view / sql_report / virtual entity
    """

    def __init__(
        self,
        name: str,
        entity_type: str,
        columns: List[RawColumn],
    ):
        self.name = name
        self.entity_type = entity_type  # table | view | sql_report | virtual
        self.columns = columns


class RawSchema:
    """
    Container utama hasil load schema mentah.
    """

    def __init__(
        self,
        source_name: str,
        source_type: str,
        entities: List[RawEntity],
    ):
        self.source_name = source_name
        self.source_type = source_type  # database | sql_report | file
        self.entities = entities


def load_schema(
    source_type: str,
    connection_config: dict,
) -> RawSchema:
    """
    Entry point utama untuk schema loading.

    Parameters
    ----------
    source_type : str
        Jenis sumber schema.
        Contoh:
        - 'postgresql'
        - 'mysql'
        - 'sqlserver'
        - 'sql_report'

    connection_config : dict
        Konfigurasi koneksi / lokasi schema.
        (Detail akan diimplementasikan di Phase berikutnya)

    Returns
    -------
    RawSchema
        Representasi mentah schema (tanpa AI, tanpa semantic).
    """

    # TODO Phase 1:
    # - Validasi source_type
    # - Routing ke loader spesifik (postgres, mysql, dll)

    raise NotImplementedError(
        "Schema loading belum diimplementasikan. "
        "Phase 1 hanya mendefinisikan struktur dan kontrak loader."
    )
