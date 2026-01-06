"""
schema_analyzer.storage.file_store
=================================

File Store bertugas untuk menyimpan dan memuat
Schema Intelligence Contract dalam bentuk file JSON.

Phase 1 scope:
- File-based persistence
- Atomic write
- Tanpa dependency database
- Tanpa logic bisnis
"""

from typing import Dict, Any
from pathlib import Path
import json
import tempfile
import os


# ---------------------------------
# Public API
# ---------------------------------

def save_contract(
    contract: Dict[str, Any],
    file_path: str | Path,
) -> None:
    """
    Menyimpan Schema Intelligence Contract ke file JSON
    dengan mekanisme atomic write.

    Parameters
    ----------
    contract : dict
        Schema Intelligence Contract (JSON-ready).
    file_path : str or Path
        Lokasi file output.
    """

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    _atomic_write_json(contract, path)


def load_contract(
    file_path: str | Path,
) -> Dict[str, Any]:
    """
    Memuat Schema Intelligence Contract dari file JSON.

    Parameters
    ----------
    file_path : str or Path
        Lokasi file contract.

    Returns
    -------
    dict
        Schema Intelligence Contract.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Contract file not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------
# Internal Helpers
# ---------------------------------

def _atomic_write_json(
    data: Dict[str, Any],
    path: Path,
) -> None:
    """
    Menulis file JSON secara atomic:
    - tulis ke file sementara
    - replace ke target path
    """

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
    ) as tmp:
        json.dump(
            data,
            tmp,
            ensure_ascii=False,
            indent=2,
        )
        tmp_path = Path(tmp.name)

    os.replace(tmp_path, path)
