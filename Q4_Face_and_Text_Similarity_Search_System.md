# Q4. Face and Text Similarity Search System

## Goal
Implement a similarity search system inside KeaBuilder to:

- Find visually similar images or templates
- Match similar text prompts or user inputs

This improves asset reuse, search quality, and personalization.

## 1. Core Design
I would use an embedding-based retrieval system.

### Two parallel indexes
- Image/face embeddings
- Text embeddings

Each asset stored in KeaBuilder gets converted into a vector representation, then indexed in a vector database for nearest-neighbor search.

## 2. Storage Design
### Primary storage
- Raw assets in S3/R2
- Metadata in PostgreSQL
- Embeddings in a vector store such as pgvector, Pinecone, Weaviate, or Qdrant

### Metadata example
```json
{
  "asset_id": "img_223",
  "workspace_id": "ws_8",
  "type": "image",
  "tags": ["fitness", "landing-page", "female-founder"],
  "file_url": "https://cdn.keabuilder.com/assets/img_223.png",
  "embedding_ref": "vec_223"
}
```

## 3. Retrieval Flow for Images/Faces
1. User uploads an image or selects an existing asset.
2. System computes an image embedding.
3. If a face is present, also compute a face-specific embedding.
4. Query the vector store for nearest matches within the same workspace.
5. Re-rank using metadata filters such as campaign, brand, or asset type.

### Use cases
- Find similar creatives
- Reuse templates with matching visual style
- Detect near-duplicate uploads
- Keep branding consistent across campaigns

## 4. Retrieval Flow for Text
1. User enters a search query such as "premium webinar funnel for coaches".
2. System converts the query to a text embedding.
3. Vector search returns semantically similar prompts, templates, or notes.
4. Results are filtered by workspace, content type, and recency.

### Use cases
- Match similar prompts from previous campaigns
- Recommend templates based on intent
- Group related leads or content requests

## 5. Matching Logic
I would use cosine similarity between the query vector and stored vectors.

### Example thresholds
- `>= 0.90`: near duplicate
- `0.80-0.89`: highly similar
- `0.70-0.79`: related
- `< 0.70`: weak match

I would also combine:
- vector similarity score
- metadata match score
- recency or popularity score

### Final ranking formula example
```text
final_score = (0.7 * vector_similarity) + (0.2 * metadata_match) + (0.1 * recency_score)
```

## 6. Face Similarity Specific Notes
For face search, the system should:

- detect faces in uploaded images
- crop the face region
- compute a face embedding
- compare only within authorized workspace boundaries

This should be privacy-aware. Face search must not be global across tenants unless explicitly allowed.

## 7. Example Query Output
```json
{
  "query": "luxury fitness landing page",
  "results": [
    {
      "asset_id": "tpl_98",
      "type": "template",
      "score": 0.91,
      "match_reason": "similar visual style and semantic intent"
    },
    {
      "asset_id": "img_223",
      "type": "image",
      "score": 0.84,
      "match_reason": "similar branding and composition"
    }
  ]
}
```

## 8. Why This Is Valuable for KeaBuilder
This makes the platform smarter over time. Users can quickly find relevant assets they already created instead of regenerating content. That saves cost, improves consistency, and gives the product a much better UX.
