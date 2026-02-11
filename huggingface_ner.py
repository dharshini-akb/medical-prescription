#!/usr/bin/env python3
"""
Hugging Face NER service for biomedical prescriptions.

Provides a thin wrapper around transformers' token-classification pipeline
using the model "d4data/biomedical-ner-all" by default.
"""

from typing import List, Dict, Optional

_TRANSFORMERS_AVAILABLE = True
try:
    from transformers import pipeline  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    _TRANSFORMERS_AVAILABLE = False


class HuggingFaceNER:
    """Encapsulates a token-classification pipeline for biomedical NER."""

    def __init__(
        self,
        model_name: str = "d4data/biomedical-ner-all",
        aggregation_strategy: str = "simple",
        device: Optional[int] = None,
    ) -> None:
        if not _TRANSFORMERS_AVAILABLE:
            raise ImportError(
                "transformers is not installed. Install with: pip install transformers torch --upgrade"
            )

        pipeline_kwargs: Dict = {
            "task": "token-classification",
            "model": model_name,
            "aggregation_strategy": aggregation_strategy,
        }

        # Allow explicit device selection when available (e.g., CUDA index or -1 for CPU)
        if device is not None:
            pipeline_kwargs["device"] = device

        self._pipe = pipeline(**pipeline_kwargs)

    def extract_entities(self, text: str, score_threshold: float = 0.5) -> List[Dict]:
        """Run NER on input text and return normalized entities.

        Returns a list of dicts with keys: entity_group, word, start, end, score
        """
        if not text or not text.strip():
            return []

        raw_results = self._pipe(text)

        entities: List[Dict] = []
        for item in raw_results:
            try:
                score = float(item.get("score", 0.0))
                if score < score_threshold:
                    continue
                entities.append(
                    {
                        "entity_group": item.get("entity_group") or item.get("entity"),
                        "word": item.get("word"),
                        "start": int(item.get("start", -1)),
                        "end": int(item.get("end", -1)),
                        "score": score,
                    }
                )
            except Exception:
                # Skip malformed items gracefully
                continue

        return entities


def is_available() -> bool:
    """Returns True if transformers is importable."""
    return _TRANSFORMERS_AVAILABLE


