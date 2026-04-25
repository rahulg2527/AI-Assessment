# Q5. Fallback and Failure Handling for Multiple AI Services

## Goal
If KeaBuilder depends on multiple AI services, the platform should continue working even when one provider fails, slows down, or times out.

## 1. Failure Types to Handle
- Provider API outage
- Timeout
- Rate limit
- Invalid response
- Partial output corruption
- Authentication or quota failure

## 2. Fallback Strategy
I would implement a provider abstraction layer with health-aware failover.

### Primary pattern
1. Send request to preferred provider.
2. If it fails with retryable error, retry with backoff.
3. If timeout or outage continues, route to backup provider.
4. If no backup is available, return a graceful pending state instead of breaking the UI.

## 3. Reliability Controls
- Circuit breaker to stop sending traffic to a failing provider
- Retry with exponential backoff for temporary failures
- Timeout budgets by job type
- Health checks and rolling provider status
- Idempotency keys so retries do not create duplicate outputs

## 4. UX Handling
The user experience should not expose raw provider errors.

### Good UX behavior
- Show `Generating...` while fallback happens in the background
- If fallback provider is used, keep the same job visible in UI
- If processing takes longer, show `Still working, we’ll notify you when it’s ready`
- If all providers fail, save the prompt and allow one-click retry

### Bad UX behavior
- Blank screen
- Unhandled API error
- Lost user prompt

## 5. Example Backend Job Lifecycle
```json
{
  "job_id": "job_441",
  "asset_type": "image",
  "primary_provider": "provider_a",
  "fallback_provider": "provider_b",
  "status": "fallback_processing",
  "attempts": [
    {
      "provider": "provider_a",
      "status": "timeout"
    },
    {
      "provider": "provider_b",
      "status": "processing"
    }
  ]
}
```

## 6. Recommended Implementation Pattern
### Provider adapter interface
- `generate(input)`
- `getStatus(jobId)`
- `cancel(jobId)`
- `normalizeOutput(rawResponse)`

Because every provider implements the same interface, KeaBuilder can swap providers without changing the rest of the application.

## 7. Why This Protects User Experience
Users only care that generation works. They should not need to know which provider handled the request. A proper fallback layer protects trust in the platform and reduces failed sessions even when external APIs are unstable.
