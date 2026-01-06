"""
schema_analyzer.main
===================

Entrypoint resmi untuk Project 1 – Schema Intelligence (Phase 1).

File ini menjalankan pipeline end-to-end:
- Load schema (dummy / placeholder)
- Normalize schema
- Build prompt
- (Optional) Call LLM
- Apply postprocessing
- Build Schema Intelligence Contract
- Save contract to file

Phase 1 notes:
- Default menggunakan dummy schema
- Aman dijalankan tanpa database
- Aman dijalankan tanpa LLM aktif
"""

from core.loader import RawSchema, RawEntity, RawColumn
from core.normalizer import normalize_schema
from core.prompt_builder import build_schema_prompt
from core.postprocessor import apply_llm_enrichment
from core.contract_builder import build_contract
from storage.file_store import save_contract
import yaml
from adapters.postgres.loader import load_postgres_schema

def load_settings():
    with open("config/settings.yaml", "r") as f:
        return yaml.safe_load(f)

def build_dummy_schema() -> RawSchema:
    """
    Dummy schema untuk demo / test Phase 1.
    """

    return RawSchema(
        source_name="demo_db",
        source_type="database",
        entities=[
            RawEntity(
                name="trx_pemeriksaan",
                entity_type="table",
                columns=[
                    RawColumn("id", "int", False),
                    RawColumn("pasien_id", "int", False),
                    RawColumn("tp_harganett", "numeric", False),
                    RawColumn("tgl_pemeriksaan", "date", False),
                ],
            )
        ],
    )


def mock_llm_response():
    """
    Mock response LLM (digunakan default di Phase 1).
    """

    return {
        "choices": [
            {
                "message": {
                    "content": """
{
  "entities": [
    {
      "name": "trx_pemeriksaan",
      "columns": [
        {
          "name": "tp_harganett",
          "semantic": "net examination revenue",
          "confidence": 0.95
        },
        {
          "name": "tgl_pemeriksaan",
          "semantic": "examination date",
          "confidence": 0.90
        }
      ]
    }
  ]
}
"""
                }
            }
        ]
    }


def run():
    print("=== Schema Analyzer | Project 1 – Phase 1 ===")

    # 1. Load settings
    settings = load_settings()
    source_type = settings.get("source", "dummy")

    # 2. Load raw schema
    if source_type == "postgres":
        pg_cfg = settings["database"]["postgres"]

        raw_schema = load_postgres_schema(
            connection_config=pg_cfg,
            include_views=pg_cfg.get("include_views", False),
            schema_names=pg_cfg.get("schema_names"),
        )
        print("[1] Raw schema loaded from PostgreSQL")

    else:
        raw_schema = build_dummy_schema()
        print("[1] Raw schema loaded (dummy)")

    # ✅ 3. NORMALIZE (INI YANG KURANG)
    schema = normalize_schema(raw_schema)
    print("[2] Schema normalized")

    # 4. Build prompt
    prompt = build_schema_prompt(schema)
    print("[3] Prompt built")

    # 5. LLM enrichment (mock)
    llm_response = mock_llm_response()
    enriched_schema = apply_llm_enrichment(schema, llm_response)
    print("[4] LLM enrichment applied (mock)")

    # 6. Build contract
    contract = build_contract(
        enriched_schema,
        schema_id="demo_schema_v1",
        llm_model="mock-llm",
        embedding_model=None,
    )
    print("[5] Schema Intelligence Contract built")

    # 7. Save contract
    output_path = "output/schema_contract_demo.json"
    save_contract(contract, output_path)
    print(f"[6] Contract saved to {output_path}")

    print("\n=== DONE ===")



if __name__ == "__main__":
    run()
