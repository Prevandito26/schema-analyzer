"""
schema_analyzer.rules.column_rules
=================================

Rule-based classifier untuk menentukan peran awal (role)
sebuah kolom berdasarkan **nama dan tipe data**.

Phase 1 scope:
- Deterministic
- Explainable
- Tanpa AI
- Tanpa asumsi bisnis spesifik

Rule di file ini:
- Boleh menghasilkan kandidat role
- TIDAK final (bisa dioverride tahap berikutnya)
"""

from typing import Optional


# ---------------------------------
# Public API
# ---------------------------------

def infer_column_role(
    column_name: str,
    data_type: str,
) -> Optional[str]:
    """
    Menentukan role awal kolom berdasarkan aturan sederhana.

    Parameters
    ----------
    column_name : str
        Nama kolom (sudah dinormalisasi, lowercase)
    data_type : str
        Tipe data canonical (string, numeric, date, bool)

    Returns
    -------
    Optional[str]
        Salah satu dari:
        - 'identifier'
        - 'metric'
        - 'date'
        - 'dimension'
        - None (tidak terklasifikasi)
    """

    name = column_name.lower()
    dtype = data_type.lower()

    # 1. Identifier (ID)
    if _is_identifier(name):
        return "identifier"

    # 2. Date / Time
    if _is_date(name, dtype):
        return "date"

    # 3. Metric (numeric measure)
    if _is_metric(dtype):
        return "metric"

    # 4. Dimension (fallback aman)
    if _is_dimension(dtype):
        return "dimension"

    return None


# ---------------------------------
# Internal Rules
# ---------------------------------

def _is_identifier(name: str) -> bool:
    """
    Deteksi kolom identifier.
    """
    return (
        name == "id"
        or name.endswith("_id")
        or name.startswith("id_")
    )


def _is_date(name: str, dtype: str) -> bool:
    """
    Deteksi kolom tanggal / waktu.
    """
    date_keywords = (
        "date",
        "time",
        "tgl",
        "tanggal",
        "created",
        "updated",
    )

    if any(keyword in name for keyword in date_keywords):
        return True

    return dtype in ("date", "datetime", "timestamp")


def _is_metric(dtype: str) -> bool:
    """
    Deteksi kolom numerik yang berpotensi sebagai metric.
    """
    return dtype in (
        "int",
        "integer",
        "bigint",
        "numeric",
        "decimal",
        "float",
        "double",
    )


def _is_dimension(dtype: str) -> bool:
    """
    Deteksi kolom kategorikal / descriptive.
    """
    return dtype in (
        "string",
        "varchar",
        "text",
        "char",
        "bool",
        "boolean",
    )
