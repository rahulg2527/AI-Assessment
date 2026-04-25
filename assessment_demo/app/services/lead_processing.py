from __future__ import annotations

from dataclasses import asdict
from typing import Iterable

from assessment_demo.app.models import ClassificationResult, LeadInput, ResponsePayload


HIGH_INTENT_KEYWORDS = {
    "urgent",
    "asap",
    "immediately",
    "launch",
    "bookings",
    "qualified leads",
    "automation",
    "follow-up",
}

DECISION_MAKER_ROLES = {"founder", "owner", "ceo", "marketing head", "director"}
ICP_COMPANY_SIZES = {"11-50", "51-200", "201-500"}
IMPORTANT_FIELDS = ("budget", "purchase_timeline", "goal", "role")


def _contains_keyword(text: str, keywords: Iterable[str]) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in keywords)


def _budget_score(budget: str) -> tuple[int, str | None]:
    normalized = budget.lower()
    if not normalized:
        return 0, None
    if any(token in normalized for token in ("2500", "3000", "5000", "month", "monthly")):
        return 30, "Budget indicates buying readiness"
    if any(token in normalized for token in ("1000", "1500")):
        return 15, "Budget suggests moderate readiness"
    return 5, "Budget shared but appears limited"


def _timeline_score(timeline: str) -> tuple[int, str | None]:
    lowered = timeline.lower()
    if not lowered:
        return 0, None
    if any(token in lowered for token in ("1 week", "2 weeks", "7 days", "14 days", "this month")):
        return 30, "High urgency with near-term timeline"
    if any(token in lowered for token in ("30 days", "1 month", "quarter", "3 months")):
        return 15, "Moderate urgency"
    return 5, "Timeline shared but not urgent"


def classify_lead(lead: LeadInput) -> ClassificationResult:
    score = 0
    reasoning: list[str] = []
    missing_fields = [field for field in IMPORTANT_FIELDS if not getattr(lead, field)]

    budget_points, budget_reason = _budget_score(lead.budget)
    score += budget_points
    if budget_reason:
        reasoning.append(budget_reason)

    timeline_points, timeline_reason = _timeline_score(lead.purchase_timeline)
    score += timeline_points
    if timeline_reason:
        reasoning.append(timeline_reason)

    if lead.role.lower() in DECISION_MAKER_ROLES:
        score += 20
        reasoning.append("Decision-maker role identified")

    if lead.company_size in ICP_COMPANY_SIZES:
        score += 10
        reasoning.append("Company size fits target segment")

    combined_text = f"{lead.goal} {lead.pain_points}"
    if _contains_keyword(combined_text, HIGH_INTENT_KEYWORDS):
        score += 10
        reasoning.append("Free-text answers show strong purchase intent")

    if missing_fields:
        score = max(score - (len(missing_fields) * 5), 0)
        reasoning.append("Some key qualification fields are missing")

    if score >= 70:
        label = "hot"
    elif score >= 40:
        label = "warm"
    else:
        label = "cold"

    confidence = 0.95 - (0.12 * len(missing_fields))
    confidence = round(max(min(confidence, 0.99), 0.35), 2)

    return ClassificationResult(
        label=label,
        score=score,
        reasoning=reasoning,
        missing_fields=missing_fields,
        confidence=confidence,
    )


def generate_response(lead: LeadInput, classification: ClassificationResult) -> ResponsePayload:
    first_name = lead.name.split()[0] if lead.name else "there"
    goal = lead.goal or "improve your funnel performance"
    company = lead.company or "your business"
    timeline = lead.purchase_timeline or "the right timing"

    if classification.missing_fields:
        subject = f"{first_name}, a quick follow-up so we can guide {company}"
        missing = ", ".join(classification.missing_fields[:2])
        message = (
            f"Hi {first_name}, thanks for reaching out. I can already see you're looking to {goal}. "
            f"To recommend the best setup for {company}, could you share a bit more about {missing}? "
            f"That will help us suggest the right funnel and follow-up automation without overcomplicating things."
        )
        tone = "helpful, human, clarifying"
    elif classification.label == "hot":
        subject = f"{first_name}, we can help you move fast on {goal}"
        message = (
            f"Hi {first_name}, thanks for the details. Based on what you shared, {company} already has a clear use case "
            f"and a strong need for faster follow-up. Since you're looking at {timeline}, I'd suggest we start with a lean "
            f"funnel plus automated lead response so opportunities are not missed. If you'd like, I can map the fastest setup for you."
        )
        tone = "warm, confident, action-oriented"
    elif classification.label == "warm":
        subject = f"{first_name}, a smart next step for {company}"
        message = (
            f"Hi {first_name}, thanks for sharing your goals. It sounds like {company} could benefit from a more structured funnel "
            f"and follow-up flow around {goal}. Before suggesting the best setup, I’d love to understand your current lead volume or timeline a bit better."
        )
        tone = "consultative, human, lightly proactive"
    else:
        subject = f"{first_name}, a simple starting point for {company}"
        message = (
            f"Hi {first_name}, thanks for reaching out. A good first step for {company} would be a simple lead capture funnel tied to one follow-up sequence. "
            f"That keeps things lightweight while giving you a clearer view of what is working. If you'd like, I can suggest a starter setup based on your goals."
        )
        tone = "friendly, low-pressure, helpful"

    return ResponsePayload(
        channel="email",
        subject=subject,
        message=message,
        tone=tone,
    )


def run_lead_workflow(lead: LeadInput) -> dict:
    classification = classify_lead(lead)
    response = generate_response(lead, classification)
    return {
        "lead": lead.to_dict(),
        "classification": classification.to_dict(),
        "response": response.to_dict(),
        "requires_human_review": classification.confidence < 0.5,
    }
