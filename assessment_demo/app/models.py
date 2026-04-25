from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class LeadInput:
    lead_id: str
    name: str
    email: str
    company: str = ""
    role: str = ""
    company_size: str = ""
    budget: str = ""
    purchase_timeline: str = ""
    goal: str = ""
    pain_points: str = ""
    source_campaign: str = ""
    country: str = ""
    business_type: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ClassificationResult:
    label: str
    score: int
    reasoning: list[str]
    missing_fields: list[str]
    confidence: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ResponsePayload:
    channel: str
    subject: str
    message: str
    tone: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ProviderStatus:
    provider: str
    healthy: bool
    latency_ms: int
    error_rate: float
    notes: str = ""


@dataclass
class GenerationRequest:
    workspace_id: str
    asset_type: str
    prompt: str
    priority: str = "normal"
    dimensions: str = ""
    duration_seconds: int = 0
    voice_style: str = ""
    brand_kit_id: str = ""
    lora_id: str = ""
    lora_strength: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class JobRecord:
    job_id: str
    workspace_id: str
    asset_type: str
    provider: str
    status: str
    input: dict[str, Any]
    output: dict[str, Any] | None = None
    retry_count: int = 0
    attempts: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
