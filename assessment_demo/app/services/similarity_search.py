from __future__ import annotations

import hashlib
import math


ASSET_CATALOG = [
    {
        "asset_id": "tpl_98",
        "type": "template",
        "text": "luxury fitness landing page with premium visuals and strong CTA",
        "tags": ["fitness", "landing-page", "luxury"],
    },
    {
        "asset_id": "img_223",
        "type": "image",
        "text": "premium gym campaign creative with founder portrait",
        "tags": ["fitness", "image", "premium"],
    },
    {
        "asset_id": "tpl_17",
        "type": "template",
        "text": "webinar registration funnel for online coaches",
        "tags": ["webinar", "coach", "funnel"],
    },
]


def _hash_embedding(text: str, dimensions: int = 12) -> list[float]:
    digest = hashlib.sha256(text.lower().encode("utf-8")).digest()
    values = []
    for index in range(dimensions):
        byte = digest[index]
        values.append((byte / 255.0) * 2 - 1)
    return values


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


def search_similar_assets(query: str, top_k: int = 3) -> dict:
    query_embedding = _hash_embedding(query)
    scored = []
    query_terms = set(query.lower().split())

    for asset in ASSET_CATALOG:
        asset_embedding = _hash_embedding(asset["text"])
        vector_similarity = _cosine_similarity(query_embedding, asset_embedding)
        metadata_match = len(query_terms.intersection(set(asset["text"].lower().split()))) / max(len(query_terms), 1)
        final_score = (0.7 * vector_similarity) + (0.3 * metadata_match)
        scored.append(
            {
                "asset_id": asset["asset_id"],
                "type": asset["type"],
                "score": round(final_score, 3),
                "match_reason": "semantic and metadata similarity",
            }
        )

    scored.sort(key=lambda item: item["score"], reverse=True)
    return {"query": query, "results": scored[:top_k]}
