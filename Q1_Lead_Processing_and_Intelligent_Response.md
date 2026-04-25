# Q1. AI Lead Processing and Intelligent Response

## Goal
Design an AI-assisted lead workflow inside KeaBuilder that classifies incoming form submissions, generates a personalized response, and gracefully handles incomplete inputs.

## 1. System Design
When a lead submits a form in a KeaBuilder funnel:

1. Frontend sends the form payload to `POST /api/leads/intake`.
2. Backend validates and normalizes the fields.
3. A scoring service classifies the lead as `hot`, `warm`, or `cold`.
4. An LLM generates a human-sounding reply using the lead context and funnel context.
5. The result is stored in the CRM timeline and optionally pushed to email, WhatsApp, or SMS automation.

## 2. Lead Classification Logic
I would not rely only on an LLM for classification. I would use a hybrid method:

- Rule-based scoring for reliability, speed, and auditability
- LLM for nuance when free-text answers exist

### Example input fields
- `budget`
- `company_size`
- `purchase_timeline`
- `role`
- `goal`
- `pain_points`
- `country`
- `source_campaign`

### Example scoring
- Budget over target threshold: `+30`
- Decision-maker role: `+20`
- Purchase timeline under 30 days: `+30`
- Company size in ICP range: `+10`
- High-intent language in free text: `+10`

### Classification thresholds
- `hot`: score `>= 70`
- `warm`: score `40-69`
- `cold`: score `< 40`

## 3. Prompt for Classification
```text
You are an AI lead qualification assistant for KeaBuilder.

Your task is to classify the lead into one of three labels: hot, warm, cold.
Use the structured form fields and the free-text answers.

Rules:
- Hot leads show urgent intent, budget readiness, and likely buying authority.
- Warm leads show relevant interest but have missing urgency, authority, or budget fit.
- Cold leads show weak fit, unclear intent, or low readiness.
- If data is missing, do not guess. Mention uncertainty clearly.

Return valid JSON only with this schema:
{
  "label": "hot|warm|cold",
  "score": 0,
  "reasoning": ["short reason 1", "short reason 2"],
  "missing_fields": ["field_name"],
  "confidence": 0.0
}

Lead data:
{{lead_json}}
```

## 4. Prompt for Response Generation
```text
You are a sales assistant inside KeaBuilder.

Write a short, natural, personalized response to a lead who submitted a funnel form.
Sound human, warm, and specific. Do not sound robotic or overly promotional.

Use:
- lead name
- their stated goal
- their timeline
- their business context
- the lead label: {{lead_label}}

Rules:
- If the lead is hot, suggest a quick next step and create urgency without pressure.
- If the lead is warm, acknowledge their interest and ask one clarifying question.
- If the lead is cold, give a helpful low-friction next step.
- If fields are incomplete, politely mention what is needed.
- Keep it under 120 words.

Return JSON:
{
  "channel": "email",
  "subject": "...",
  "message": "...",
  "tone": "..."
}

Lead data:
{{lead_json}}
```

## 5. Making Responses Feel Human and Personalized
- Use the lead's name, business type, and stated goal.
- Reference the exact pain point they typed instead of using generic templates.
- Match tone to intent: urgent for hot leads, consultative for warm leads, helpful for cold leads.
- Keep the reply short and action-oriented.
- Add one contextual question instead of multiple sales questions.
- Use saved brand voice instructions per KeaBuilder workspace.

Example personalization rule:
- If `business_type = gym` and `goal = get more booked consultations`, mention lead capture, reminder automation, and follow-up funnels instead of generic marketing language.

## 6. Handling Incomplete or Unclear Inputs
- Validate required fields before classification.
- Mark uncertain fields in `missing_fields`.
- Lower confidence when important data is absent.
- Route incomplete leads into a follow-up clarification flow.
- Ask only one or two missing-value questions to reduce friction.
- If free text is ambiguous, store the raw input and show a human-review flag when confidence is low.

### Example clarification message
"Thanks, Rahul. I can help with that. To point you in the right direction, are you looking to launch in the next 30 days, or just exploring options right now?"

## 7. Sample Input -> Output
### Sample Input JSON
```json
{
  "lead_id": "lead_1042",
  "name": "Rahul Mehta",
  "email": "rahul@example.com",
  "company": "FitGrowth Studio",
  "role": "Founder",
  "company_size": "11-50",
  "budget": "2500 USD/month",
  "purchase_timeline": "within 2 weeks",
  "goal": "Need a funnel and follow-up automation to get more trial bookings",
  "pain_points": "We lose leads because nobody follows up fast enough",
  "source_campaign": "Meta Ads - April",
  "country": "India"
}
```

### Classification Output JSON
```json
{
  "label": "hot",
  "score": 86,
  "reasoning": [
    "Founder-level decision maker",
    "High urgency with a 2-week timeline",
    "Clear pain point tied to conversion loss",
    "Budget indicates buying readiness"
  ],
  "missing_fields": [],
  "confidence": 0.94
}
```

### Response Output JSON
```json
{
  "channel": "email",
  "subject": "Rahul, we can help you speed up trial booking follow-up",
  "message": "Hi Rahul, thanks for sharing the details. It sounds like FitGrowth Studio is already generating interest, but leads are dropping because follow-up is too slow. Since you're aiming to move within the next two weeks, I’d suggest we set up a simple booking funnel with instant lead capture and automated reminders first. If you want, I can outline the fastest setup for your current ad traffic and booking flow.",
  "tone": "warm, consultative, action-oriented"
}
```

## 8. Why This Approach Fits KeaBuilder
This design fits KeaBuilder because it connects directly to funnel forms, CRM/contact records, and automation workflows. It is simple enough to ship fast, but structured enough to scale with more channels, better prompts, and human review when confidence is low.
