"""
schema_analyzer.rules.naming_rules
=================================

Aturan normalisasi nama entity dan kolom.

File ini berisi **aturan ringan dan deterministic** untuk membersihkan
dan menyeragamkan penamaan sebelum diproses lebih lanjut.

Phase 1 scope:
- String normalization saja
- Tanpa asumsi bisnis
- Tanpa AI
- Tidak mengubah makna data
"""

import re


# ---------------------------------
# Public API
# ---------------------------------

def normalize_name(name: str) -> str:
    """
    Normalisasi nama entity / kolom.

    Aturan saat ini:
    - lowercase
    - strip whitespace
    - ganti spasi dengan underscore
    - hapus karakter non-alfanumerik (kecuali underscore)

    Parameters
    ----------
    name : str
        Nama asli dari sumber schema.

    Returns
    -------
    str
        Nama yang sudah dinormalisasi.
    """

    if not name:
        return name

    value = name.strip().lower()

    # ganti spasi dengan underscore
    value = value.replace(" ", "_")

    # hapus karakter aneh (kecuali underscore)
    value = re.sub(r"[^a-z0-9_]", "", value)

    # hindari underscore berulang
    value = re.sub(r"_+", "_", value)

    return value


# ---------------------------------
# Optional helpers (future use)
# ---------------------------------

def remove_prefix(name: str, prefixes: tuple[str, ...]) -> str:
    """
    Menghapus prefix tertentu dari nama kolom / entity.

    Contoh:
    - tbl_user -> user
    - vw_sales -> sales

    Belum dipakai di Phase 1.
    """

    for prefix in prefixes:
        if name.startswith(prefix):
            return name[len(prefix):]

    return name
