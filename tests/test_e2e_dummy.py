from core.normalizer import normalize_schema
from core.prompt_builder import build_schema_prompt
from core.postprocessor import apply_llm_enrichment
from core.contract_builder import build_contract
from storage.file_store import save_contract

from core.loader import RawSchema, RawEntity, RawColumn


def run_dummy_e2e():
    # ----------------------------------
    # 1. Dummy RawSchema
    # ----------------------------------
    raw_schema = RawSchema(
        source_name="dummy_db",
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

    # ----------------------------------
    # 2. Normalize
    # ----------------------------------
    schema = normalize_schema(raw_schema)

    # ----------------------------------
    # 3. Build Prompt
    # ----------------------------------
    prompt = build_schema_prompt(schema)

    print("=== PROMPT (USER PAYLOAD) ===")
    print(prompt["user"])

    # ----------------------------------
    # 4. Mock LLM Response
    # ----------------------------------
    mock_llm_response = {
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

    # ----------------------------------
    # 5. Apply Postprocessor
    # ----------------------------------
    enriched_schema = apply_llm_enrichment(schema, mock_llm_response)

    # ----------------------------------
    # 6. Build Contract
    # ----------------------------------
    contract = build_contract(
        enriched_schema,
        schema_id="dummy_schema_v1",
        llm_model="mock-llm",
        embedding_model=None,
    )

    # ----------------------------------
    # 7. Save Contract
    # ----------------------------------
    save_contract(contract, "output/schema_contract_dummy.json")

    print("\n=== CONTRACT GENERATED ===")
    print(contract)


if __name__ == "__main__":
    run_dummy_e2e()
