from __future__ import annotations

from assessment_demo.app.models import GenerationRequest, ProviderStatus


DEFAULT_PROVIDER_BY_ASSET = {
    "image": "stability_ai",
    "video": "runway",
    "voice": "elevenlabs",
}

BACKUP_PROVIDER_BY_ASSET = {
    "image": "replicate",
    "video": "pika",
    "voice": "azure_tts",
}


def select_provider(request: GenerationRequest, provider_health: dict[str, ProviderStatus]) -> dict:
    primary = DEFAULT_PROVIDER_BY_ASSET[request.asset_type]
    backup = BACKUP_PROVIDER_BY_ASSET[request.asset_type]
    primary_status = provider_health[primary]
    backup_status = provider_health[backup]

    if primary_status.healthy and primary_status.error_rate < 0.2:
        selected = primary
        reason = "primary provider healthy"
    elif backup_status.healthy:
        selected = backup
        reason = "fallback selected due to primary degradation"
    else:
        selected = primary
        reason = "both degraded, routing to primary with retry policy"

    return {
        "asset_type": request.asset_type,
        "selected_provider": selected,
        "primary_provider": primary,
        "backup_provider": backup,
        "reason": reason,
    }
