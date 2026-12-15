"""Thin HTTP client for the Mistral API (chat, embeddings, OCR).

Plain httpx instead of the SDK: fewer dependencies, and we need our own retry logic anyway,
because the free tier rate-limits aggressively (HTTP 429).
"""

import base64
import json
import re
import time
from typing import Dict, List, Optional

import httpx

from app import config

RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 6
EMBED_BATCH_WORDS = 6000   # ~8K tokens per embeddings request, safely under the limit


class MistralError(RuntimeError):
    pass


class MistralClient:
    def __init__(self, api_key: str = config.MISTRAL_API_KEY, base_url: str = config.MISTRAL_BASE_URL):
        if not api_key:
            raise MistralError("MISTRAL_API_KEY is not set. Copy .env.example to .env and add your key.")
        self._http = httpx.Client(base_url=base_url, timeout=120,
                                  headers={"Authorization": f"Bearer {api_key}"})

    def _post(self, path: str, payload: dict) -> dict:
        """POST with exponential backoff on rate limits and transient server errors."""
        delay = 1.0
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                response = self._http.post(path, json=payload)
            except httpx.TransportError as exc:
                if attempt == MAX_ATTEMPTS:
                    raise MistralError(f"Network error calling {path}: {exc}") from exc
            else:
                if response.status_code == 200:
                    return response.json()
                if response.status_code not in RETRY_STATUS or attempt == MAX_ATTEMPTS:
                    raise MistralError(f"{path} failed ({response.status_code}): {response.text[:300]}")
                retry_after = response.headers.get("retry-after")
                if retry_after and retry_after.replace(".", "").isdigit():
                    delay = max(delay, float(retry_after))
            time.sleep(delay)
            delay = min(delay * 2, 30)
        raise MistralError(f"{path} failed after {MAX_ATTEMPTS} attempts")

    # ---- Chat -------------------------------------------------------------------------
    def chat(self, messages: List[Dict[str, str]], model: str = config.FAST_MODEL,
             json_mode: bool = False, temperature: float = 0.0, max_tokens: int = 1200) -> str:
        payload = {"model": model, "messages": messages,
                   "temperature": temperature, "max_tokens": max_tokens}
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        data = self._post("/chat/completions", payload)
        return data["choices"][0]["message"]["content"]

    def chat_json(self, messages: List[Dict[str, str]], model: str = config.FAST_MODEL,
                  max_tokens: int = 1200) -> dict:
        """Chat call that must return a JSON object."""
        text = self.chat(messages, model=model, json_mode=True, max_tokens=max_tokens)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if not match:
                raise MistralError(f"Expected JSON, got: {text[:200]}")
            return json.loads(match.group(0))

    # ---- Embeddings -------------------------------------------------------------------
    def embed(self, texts: List[str]) -> List[List[float]]:
        """Embed many texts, batching requests by approximate size."""
        vectors, batch, batch_words = [], [], 0
        for text in texts:
            words = len(text.split())
            if batch and batch_words + words > EMBED_BATCH_WORDS:
                vectors.extend(self._embed_batch(batch))
                batch, batch_words = [], 0
            batch.append(text)
            batch_words += words
        if batch:
            vectors.extend(self._embed_batch(batch))
        return vectors

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        data = self._post("/embeddings", {"model": config.EMBED_MODEL, "input": texts})
        return [item["embedding"] for item in sorted(data["data"], key=lambda d: d["index"])]

    # ---- OCR --------------------------------------------------------------------------
    def ocr_pages(self, pdf_bytes: bytes, page_numbers: List[int]) -> Dict[int, str]:
        """OCR selected pages (1-based) of a PDF; returns {page_number: text}."""
        if not page_numbers:
            return {}
        data_url = "data:application/pdf;base64," + base64.b64encode(pdf_bytes).decode()
        data = self._post("/ocr", {"model": config.OCR_MODEL,
                                   "document": {"type": "document_url", "document_url": data_url},
                                   "pages": [n - 1 for n in page_numbers]})
        return {page["index"] + 1: _markdown_to_text(page.get("markdown", ""))
                for page in data.get("pages", [])}


def _markdown_to_text(markdown: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", markdown)   # drop image placeholders
    text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)  # drop heading markers
    return re.sub(r"\n{3,}", "\n\n", text).strip()
