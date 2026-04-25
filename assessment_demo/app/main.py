from __future__ import annotations

import json
from pathlib import Path

from assessment_demo.app.models import GenerationRequest, LeadInput, ProviderStatus
from assessment_demo.app.services.content_router import select_provider
from assessment_demo.app.services.fallback import execute_with_fallback
from assessment_demo.app.services.job_queue import summarize_queue
from assessment_demo.app.services.lead_processing import run_lead_workflow
from assessment_demo.app.services.lora_pipeline import build_lora_inference_payload
from assessment_demo.app.services.similarity_search import search_similar_assets


BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_DIR = BASE_DIR / "sample_inputs"
OUTPUT_DIR = BASE_DIR / "sample_outputs"


PROVIDER_HEALTH = {
    "stability_ai": ProviderStatus("stability_ai", healthy=False, latency_ms=6800, error_rate=0.34, notes="timeout spike"),
    "replicate": ProviderStatus("replicate", healthy=True, latency_ms=2200, error_rate=0.05),
    "runway": ProviderStatus("runway", healthy=True, latency_ms=3100, error_rate=0.07),
    "pika": ProviderStatus("pika", healthy=True, latency_ms=2800, error_rate=0.06),
    "elevenlabs": ProviderStatus("elevenlabs", healthy=True, latency_ms=900, error_rate=0.03),
    "azure_tts": ProviderStatus("azure_tts", healthy=True, latency_ms=1100, error_rate=0.02),
}


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def generate_demo_outputs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    hot_lead = LeadInput(**_load_json(INPUT_DIR / "lead_hot.json"))
    incomplete_lead = LeadInput(**_load_json(INPUT_DIR / "lead_incomplete.json"))

    hot_result = run_lead_workflow(hot_lead)
    incomplete_result = run_lead_workflow(incomplete_lead)
    _write_json(OUTPUT_DIR / "lead_hot_output.json", hot_result)
    _write_json(OUTPUT_DIR / "lead_incomplete_output.json", incomplete_result)

    image_request = GenerationRequest(**_load_json(INPUT_DIR / "image_request.json"))
    video_request = GenerationRequest(**_load_json(INPUT_DIR / "video_request.json"))
    voice_request = GenerationRequest(**_load_json(INPUT_DIR / "voice_request.json"))

    routes = {
        "image_route": select_provider(image_request, PROVIDER_HEALTH),
        "video_route": select_provider(video_request, PROVIDER_HEALTH),
        "voice_route": select_provider(voice_request, PROVIDER_HEALTH),
    }
    _write_json(OUTPUT_DIR / "content_routes.json", routes)

    lora_payload = build_lora_inference_payload(image_request)
    _write_json(OUTPUT_DIR / "lora_inference_payload.json", lora_payload)

    fallback_health = dict(PROVIDER_HEALTH)
    fallback_health["stability_ai"] = ProviderStatus(
        "stability_ai",
        healthy=True,
        latency_ms=1900,
        error_rate=0.04,
        notes="healthy at routing time, later timed out during execution",
    )
    fallback_result = execute_with_fallback(image_request, fallback_health)
    _write_json(OUTPUT_DIR / "fallback_result.json", fallback_result.to_dict())

    similarity_result = search_similar_assets("luxury fitness landing page")
    _write_json(OUTPUT_DIR / "similarity_results.json", similarity_result)

    queue_summary = summarize_queue(
        [
            {"job_id": "job_1001", "type": "image", "priority": "high_priority", "estimated_cost": 0.12},
            {"job_id": "job_1002", "type": "video", "priority": "normal_priority", "estimated_cost": 0.85},
            {"job_id": "job_1003", "type": "voice", "priority": "high_priority", "estimated_cost": 0.08},
            {"job_id": "job_1004", "type": "image", "priority": "low_priority", "estimated_cost": 0.10},
        ]
    )
    _write_json(OUTPUT_DIR / "queue_summary.json", queue_summary)


if __name__ == "__main__":
    generate_demo_outputs()
    print("Sample outputs generated successfully.")
