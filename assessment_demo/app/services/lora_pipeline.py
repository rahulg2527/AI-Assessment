from __future__ import annotations

from assessment_demo.app.models import GenerationRequest


def build_lora_inference_payload(request: GenerationRequest) -> dict:
    prompt = request.prompt
    if request.lora_id:
        trigger_word = request.lora_id.replace("-", "_")
        prompt = f"{prompt}, featuring {trigger_word}"

    return {
        "workspace_id": request.workspace_id,
        "provider": "stability_ai",
        "base_model": "sdxl",
        "task": "image_generation",
        "prompt": prompt,
        "dimensions": request.dimensions or "1024x1024",
        "lora": {
            "enabled": bool(request.lora_id),
            "lora_id": request.lora_id,
            "strength": request.lora_strength or 0.0,
        },
    }
