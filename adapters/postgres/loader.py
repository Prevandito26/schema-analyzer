"""
schema_analyzer.adapters.postgres.loader
========================================

PostgreSQL Schema Loader bertugas untuk membaca **metadata schema**
dari database PostgreSQL dan mengubahnya menjadi `RawSchema`
yang digunakan oleh core pipeline.

Phase 1.5 scope:
- Metadata ONLY (table, column)
- Menggunakan PostgreSQL system catalog / information_schema
- TANPA membaca data row
- TANPA semantic inference
- TANPA LLM

File ini adalah ADAPTER:
- Tahu PostgreSQL
- Tahu SQL metadata
- TIDAK tahu normalizer
- TIDAK tahu AI
- TIDAK tahu output contract
"""

from typing import Dict, List
import psycopg2
from psycopg2.extras import RealDictCursor


# NOTE:
# Import core model (dependency arah ke core, bukan sebaliknya)
from core.loader import RawSchema, RawEntity, RawColumn


# ---------------------------------
# Public API
# ---------------------------------

def load_postgres_schema(
    connection_config: Dict[str, str],
    include_views: bool = False,
    schema_names: List[str] | None = None,
) -> RawSchema:
    """
    Load metadata schema dari PostgreSQL dan mapping ke RawSchema.

    Phase 1.5:
    - Metadata ONLY
    - Tidak membaca data row
    - Tidak infer semantic
    """

    if schema_names is None:
        schema_names = ["public"]

    # -----------------------------
    # 1. Validasi config minimal
    # -----------------------------
    required_keys = {"host", "port", "database", "user", "password"}
    missing = required_keys - set(connection_config.keys())
    if missing:
        raise ValueError(f"Missing PostgreSQL connection keys: {missing}")

    # -----------------------------
    # 2. Koneksi PostgreSQL
    # -----------------------------
    conn = psycopg2.connect(
        host=connection_config["host"],
        port=connection_config["port"],
        dbname=connection_config["database"],
        user=connection_config["user"],
        password=connection_config["password"],
    )

    try:
        # -----------------------------
        # 3. Fetch tables / views
        # -----------------------------
        tables = _fetch_tables(
            conn=conn,
            include_views=include_views,
            schema_names=schema_names,
        )

        # -----------------------------
        # 4. Fetch columns per table
        # -----------------------------
        columns_by_table = {}

        for table in tables:
            schema_name = table["table_schema"]
            table_name = table["table_name"]

            columns = _fetch_columns(
                conn=conn,
                table_name=table_name,
                schema_name=schema_name,
            )

            columns_by_table[(schema_name, table_name)] = columns

        # -----------------------------
        # 5. Mapping ke RawSchema
        # -----------------------------
        raw_schema = _map_to_raw_schema(
            source_name=connection_config["database"],
            tables=tables,
            columns_by_table=columns_by_table,
        )

        return raw_schema

    finally:
        conn.close()



# ---------------------------------
# Internal helpers (placeholders)
# ---------------------------------

def _fetch_tables(
    conn,
    include_views: bool,
    schema_names: List[str],
) -> List[Dict[str, str]]:
    """
    Mengambil metadata table / view dari PostgreSQL.

    Parameters
    ----------
    conn : psycopg2 connection
        Koneksi PostgreSQL aktif.
    include_views : bool
        Apakah VIEW disertakan.
    schema_names : list[str]
        Daftar schema PostgreSQL (misal ['public']).

    Returns
    -------
    list of dict
        Contoh:
        [
            {
                "table_schema": "public",
                "table_name": "trx_pemeriksaan",
                "table_type": "BASE TABLE"
            }
        ]
    """

    if not schema_names:
        schema_names = ["public"]

    table_types = ["BASE TABLE"]
    if include_views:
        table_types.append("VIEW")

    query = """
        SELECT
            table_schema,
            table_name,
            table_type
        FROM information_schema.tables
        WHERE table_schema = ANY(%s)
          AND table_type = ANY(%s)
        ORDER BY table_schema, table_name
    """

    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query, (schema_names, table_types))
        rows = cur.fetchall()

    # rows sudah berbentuk list[dict]
    return rows


def _fetch_columns(
    conn,
    table_name: str,
    schema_name: str,
) -> List[Dict[str, str]]:
    """
    Mengambil metadata kolom dari sebuah table PostgreSQL.

    Parameters
    ----------
    conn : psycopg2 connection
        Koneksi PostgreSQL aktif.
    table_name : str
        Nama table.
    schema_name : str
        Nama schema (misal: 'public').

    Returns
    -------
    list of dict
        Contoh:
        [
            {
                "column_name": "tp_harganett",
                "data_type": "numeric",
                "is_nullable": "NO",
                "column_default": null,
                "ordinal_position": 3
            }
        ]
    """

    query = """
        SELECT
            column_name,
            data_type,
            is_nullable,
            column_default,
            ordinal_position
        FROM information_schema.columns
        WHERE table_schema = %s
          AND table_name = %s
        ORDER BY ordinal_position
    """

    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query, (schema_name, table_name))
        rows = cur.fetchall()

    return rows


def _map_to_raw_schema(
    source_name: str,
    tables: List[Dict[str, str]],
    columns_by_table: Dict[str, List[Dict[str, str]]],
) -> RawSchema:
    """
    Mapping metadata PostgreSQL ke RawSchema (core model).

    Parameters
    ----------
    source_name : str
        Nama database (akan menjadi source_name RawSchema).
    tables : list of dict
        Hasil dari _fetch_tables().
    columns_by_table : dict
        Mapping:
        {
            (schema_name, table_name): [ column_dict, ... ]
        }

    Returns
    -------
    RawSchema
        Representasi mentah schema PostgreSQL.
    """

    entities: List[RawEntity] = []

    for table in tables:
        schema_name = table["table_schema"]
        table_name = table["table_name"]
        table_type = table["table_type"]

        # Tentukan entity_type sesuai kontrak core
        if table_type == "BASE TABLE":
            entity_type = "table"
        elif table_type == "VIEW":
            entity_type = "view"
        else:
            # fallback aman
            entity_type = "table"

        raw_columns: List[RawColumn] = []

        column_rows = columns_by_table.get(
            (schema_name, table_name),
            []
        )

        for col in column_rows:
            raw_columns.append(
                RawColumn(
                    name=col["column_name"],
                    data_type=col["data_type"],
                    nullable=(col["is_nullable"] == "YES"),
                    default=col.get("column_default"),
                )
            )

        entities.append(
            RawEntity(
                name=table_name,
                entity_type=entity_type,
                columns=raw_columns,
            )
        )

    return RawSchema(
        source_name=source_name,
        source_type="postgresql",
        entities=entities,
    )

