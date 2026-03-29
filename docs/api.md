# API Documentation

## Base URL

```
http://localhost:8000
```

Swagger:
```
/docs
```

---

## POST /api/chat

Unified endpoint for all interactions.

---

## Request

### Text

```json
{
  "message": "Show me running shoes under $100",
  "context": {}
}
```

---

### Image (multipart)

- file: image
- message: optional
- context: optional

---

## Response

```json
{
  "message": "...",
  "response_type": "recommendation",
  "products": [],
  "context": {},
  "meta": {}
}
```

---

## Supported Flows

### Chat
```
What can you do?
```

### Recommendation
```
Show me running shoes under $100
```

### Refinement
```
Only black ones
```

### Comparison
```
Compare the first two
```

### Image Search
Upload image + optional:
```
Find something like this
```

---

## Other Endpoints

### GET /api/health
Health check

### GET /api/products
Returns catalog

### POST /api/search/image
Direct image search

---

## Notes

- All results are catalog-grounded
- No hallucinated products
- LLM used only for explanation
- Structured responses for frontend consistency