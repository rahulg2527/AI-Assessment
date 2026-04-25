# KeaBuilder AI Assessment Demo

This is a lightweight Python implementation that demonstrates how AI capabilities could be built inside KeaBuilder for:

- lead qualification and personalized responses
- multi-provider content generation routing
- LoRA-aware image generation requests
- text/image similarity search
- provider fallback and timeout handling
- high-volume AI job orchestration

## Project Structure

```text
assessment_demo/
  app/
    main.py
    models.py
    services/
  sample_inputs/
  sample_outputs/
  tests/
```

## What This Demo Includes

### 1. Lead intake workflow
- Accepts form-like lead payloads
- Scores leads as `hot`, `warm`, or `cold`
- Generates a personalized response
- Handles incomplete inputs with clarification prompts

### 2. Content routing workflow
- Routes image, video, and voice generation to different providers
- Tracks fallback behavior if a provider fails

### 3. LoRA support
- Shows how a selected LoRA is attached to an image inference request

### 4. Similarity search
- Demonstrates text and image similarity search using simple deterministic embeddings

### 5. High-volume request handling
- Simulates a queue-driven orchestration model with priority and retries

## Run Locally

### Option 1. Generate sample outputs
```powershell
python -m assessment_demo.app.main
```

This writes fresh output files into `assessment_demo/sample_outputs/`.

### Option 2. Run unit tests
```powershell
python -m unittest discover -s .\assessment_demo\tests
```

## Notes
- This demo uses deterministic local logic instead of live external AI APIs so it can run offline.
- In production, the provider adapter layer would call real models and services.
