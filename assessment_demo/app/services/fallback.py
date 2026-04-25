from __future__ import annotations

from assessment_demo.app.models import GenerationRequest, JobRecord, ProviderStatus
from assessment_demo.app.services.content_router import select_provider


SIMULATED_PROVIDER_RESULTS = {
    "stability_ai": "timeout",
    "replicate": "success",
    "runway": "success",
    "pika": "success",
    "elevenlabs": "success",
    "azure_tts": "success",
}


def execute_with_fallback(
    request: GenerationRequest,
    provider_health: dict[str, ProviderStatus],
    job_id: str = "job_demo_001",
) -> JobRecord:
    route = select_provider(request, provider_health)
    primary = route["selected_provider"]
    backup = route["backup_provider"] if route["backup_provider"] != primary else route["primary_provider"]

    job = JobRecord(
        job_id=job_id,
        workspace_id=request.workspace_id,
        asset_type=request.asset_type,
        provider=primary,
        status="processing",
        input=request.to_dict(),
    )

    primary_result = SIMULATED_PROVIDER_RESULTS.get(primary, "success")
    job.attempts.append({"provider": primary, "status": primary_result})

    if primary_result == "success":
        job.status = "completed"
        job.output = {
            "asset_url": f"https://cdn.keabuilder.com/{job.job_id}.{request.asset_type}",
            "message": f"Generated via {primary}",
        }
        return job

    backup_result = SIMULATED_PROVIDER_RESULTS.get(backup, "failed")
    job.retry_count += 1
    job.attempts.append({"provider": backup, "status": backup_result})

    if backup_result == "success":
        job.provider = backup
        job.status = "fallback_completed"
        job.output = {
            "asset_url": f"https://cdn.keabuilder.com/{job.job_id}.{request.asset_type}",
            "message": f"Primary provider failed, completed via {backup}",
        }
    else:
        job.status = "failed"
        job.output = {"message": "All providers failed. Prompt saved for retry."}

    return job
