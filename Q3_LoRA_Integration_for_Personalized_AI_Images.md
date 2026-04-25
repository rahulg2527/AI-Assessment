# Q3. LoRA Integration for Personalized AI Images

## Goal
Allow KeaBuilder users to generate personalized images with consistent faces, brand identity, or visual style by using pre-trained LoRA models in the inference pipeline.

## 1. Why LoRA
LoRA is a lightweight way to adapt a base image model to a specific subject or brand style without fine-tuning the full model. This is useful for:

- Consistent faces across campaigns
- Brand-specific visual identity
- Reusable style packs for different clients

## 2. Integration Approach
I would integrate LoRA at the image inference layer.

### Pipeline
1. User selects a brand character, face profile, or style preset in KeaBuilder.
2. The frontend sends the generation request with `lora_id`.
3. Backend loads the base model config plus the selected LoRA reference.
4. Inference service applies the LoRA weights during generation.
5. Final image is returned and stored as a KeaBuilder asset.

### Example request
```json
{
  "workspace_id": "ws_14",
  "prompt": "Create a clean hero image of our founder speaking on stage",
  "negative_prompt": "blurry, distorted face, extra fingers",
  "lora_id": "founder_face_v2",
  "strength": 0.75,
  "size": "1024x1024"
}
```

## 3. How It Works Inside KeaBuilder
### User flow
1. User uploads reference photos or selects a previously trained identity pack.
2. Admin or background job associates those assets with a pre-trained LoRA.
3. In the image generation panel, the user chooses:
   - base model
   - style
   - LoRA identity
   - LoRA strength
4. KeaBuilder sends the request to the image inference service.
5. Generated outputs are shown in the asset gallery with the prompt and LoRA metadata.

## 4. Recommended System Components
- Object storage for reference images and outputs
- Metadata DB for LoRA records
- Inference service using a diffusion runtime
- Queue for long-running jobs
- Safety checks and moderation

## 5. Example Data Model
```json
{
  "lora_id": "founder_face_v2",
  "workspace_id": "ws_14",
  "name": "Founder Face Pack",
  "base_model": "sdxl",
  "file_url": "s3://keabuilder/lora/founder_face_v2.safetensors",
  "trigger_word": "drm_founder",
  "status": "ready",
  "created_at": "2026-04-25T10:30:00Z"
}
```

## 6. Prompt Construction
KeaBuilder can automatically inject the LoRA trigger token into the prompt so users do not need to understand the technical detail.

### Internal prompt example
```text
Portrait of drm_founder giving a confident keynote on a modern stage, premium brand lighting, realistic photography
```

## 7. Important Controls
- LoRA strength slider to balance consistency vs creativity
- Workspace-level access control so users only access their own identity packs
- GPU queue for generation workload isolation
- Versioning for LoRA updates
- Content moderation to prevent misuse of personal identity models

## 8. Why This Fits KeaBuilder
This feature would let users create on-brand creatives directly inside the funnel builder without leaving the platform. It supports repeatable visual identity, which is especially valuable for creators, coaches, agencies, and businesses running ads or landing pages at scale.
