"""
schema_analyzer.core.llm_client
===============================

LLM Client adalah wrapper tipis untuk berkomunikasi dengan
Local LLM API (LM Studio atau OpenAI-compatible server).

Phase 1 scope:
- HANYA mengirim prompt
- HANYA menerima response mentah
- TIDAK melakukan parsing semantic
- TIDAK melakukan validasi contract
- TIDAK mengandung logic bisnis

Tujuan utama file ini:
- Memisahkan dependency HTTP / LLM dari core logic
- Membuat LLM mudah diganti tanpa ubah pipeline
"""

from typing import Dict, Any, Optional
import requests
import json
import logging


DEFAULT_TIMEOUT = 60  # seconds


class LLMClient:
    """
    Client untuk memanggil Local LLM API (LM Studio).
    """

    def __init__(
        self,
        base_url: str = "http://localhost:1234/v1",
        model: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    # -----------------------------
    # Public API
    # -----------------------------

    def chat(
        self,
        system_prompt: str,
        user_payload: Dict[str, Any],
        temperature: float = 0.1,
        max_tokens: int = 1024,
    ) -> Dict[str, Any]:
        """
        Mengirim prompt ke LLM dan mengembalikan response mentah.

        Parameters
        ----------
        system_prompt : str
            System instruction untuk LLM.
        user_payload : dict
            Payload user (JSON-serializable).
        temperature : float
            Temperature sampling (default rendah).
        max_tokens : int
            Batas token response.

        Returns
        -------
        Dict[str, Any]
            Response mentah dari LLM (JSON).
        """

        url = f"{self.base_url}/chat/completions"

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": json.dumps(
                        user_payload,
                        ensure_ascii=False,
                        indent=2,
                    ),
                },
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        logging.debug("Sending request to LLM: %s", url)

        response = requests.post(
            url,
            json=payload,
            timeout=self.timeout,
        )

        response.raise_for_status()

        return response.json()
