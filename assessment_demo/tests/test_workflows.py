import unittest

from assessment_demo.app.models import GenerationRequest, LeadInput, ProviderStatus
from assessment_demo.app.services.content_router import select_provider
from assessment_demo.app.services.lead_processing import classify_lead
from assessment_demo.app.services.lora_pipeline import build_lora_inference_payload


class WorkflowTests(unittest.TestCase):
    def test_hot_lead_classification(self):
        lead = LeadInput(
            lead_id="l1",
            name="Rahul Mehta",
            email="rahul@example.com",
            company="FitGrowth Studio",
            role="Founder",
            company_size="11-50",
            budget="2500 USD/month",
            purchase_timeline="within 2 weeks",
            goal="Need a funnel and follow-up automation",
            pain_points="We lose leads because nobody follows up fast enough",
        )
        result = classify_lead(lead)
        self.assertEqual(result.label, "hot")
        self.assertGreaterEqual(result.score, 70)

    def test_router_uses_backup_when_primary_is_unhealthy(self):
        request = GenerationRequest(workspace_id="ws1", asset_type="image", prompt="hero image")
        health = {
            "stability_ai": ProviderStatus("stability_ai", healthy=False, latency_ms=6500, error_rate=0.4),
            "replicate": ProviderStatus("replicate", healthy=True, latency_ms=2400, error_rate=0.04),
            "runway": ProviderStatus("runway", healthy=True, latency_ms=3000, error_rate=0.07),
            "pika": ProviderStatus("pika", healthy=True, latency_ms=2900, error_rate=0.06),
            "elevenlabs": ProviderStatus("elevenlabs", healthy=True, latency_ms=700, error_rate=0.03),
            "azure_tts": ProviderStatus("azure_tts", healthy=True, latency_ms=900, error_rate=0.02),
        }
        route = select_provider(request, health)
        self.assertEqual(route["selected_provider"], "replicate")

    def test_lora_payload_contains_lora_metadata(self):
        request = GenerationRequest(
            workspace_id="ws1",
            asset_type="image",
            prompt="portrait",
            lora_id="founder_face_v2",
            lora_strength=0.8,
        )
        payload = build_lora_inference_payload(request)
        self.assertTrue(payload["lora"]["enabled"])
        self.assertEqual(payload["lora"]["lora_id"], "founder_face_v2")


if __name__ == "__main__":
    unittest.main()
