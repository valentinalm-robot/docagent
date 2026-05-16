import os, json, logging
from agent.embedder import query_collection
from templates.manual_template import MANUAL_SECTIONS

logger = logging.getLogger(__name__)

MODEL = "gemini-flash-lite-latest"


def get_client():
    from google import genai
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise ValueError("GEMINI_API_KEY not set")
    return genai.Client(api_key=key)


def generate_section(client, product_name, section):
    from google import genai

    all_fields = [f for sub in section.get("subsections", []) for f in sub.get("fields", [])]

    query = section["title"] + ": " + ", ".join(f["label"] for f in all_fields[:8])
    chunks = query_collection(product_name, query, n_results=10)
    context = "\n\n---\n\n".join(
        f"[Source: {c['filename']} | Relevance: {c['relevance']}]\n{c['text']}"
        for c in chunks
    ) if chunks else "No relevant documents found in the indexed files."

    fields_str = "\n".join(
        f"- {f['name']}: {f['label']} ({'REQUIRED' if f['required'] else 'optional'})"
        for f in all_fields
    )

    prompt = f"""You are a technical documentation specialist for Robot.com (autonomous robotics company).
Fill in maintenance manual section "{section['title']}" for product: "{product_name}".

Fields to fill:
{fields_str}

Source documents:
{context}

Rules:
- Extract exact values from source documents when available → status: "confirmed"
- If info is indirect or uncertain → status: "low_confidence"
- If completely absent → status: "missing", add helpful suggestion
- Use SI units. Be concise but complete.

Return ONLY a JSON object with this exact structure (no markdown, no extra text):
{{"field_name": {{"value": "...", "status": "confirmed|low_confidence|missing", "source": "filename or empty string", "suggestion": "where to find if missing or empty string"}}}}

Include ALL fields listed above."""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        text = response.text.strip()
        # Strip markdown fences if present despite JSON mode
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.lower().startswith("json"):
                text = text[4:]
            text = text.strip()
        raw = json.loads(text)
        # Normalize null values to empty strings so Streamlit text_input doesn't crash
        for k, v in raw.items():
            if isinstance(v, dict) and v.get("value") is None:
                v["value"] = ""
        return raw
    except Exception as e:
        logger.error(f"Gemini error on {section['id']}: {e}")
        return {
            f["name"]: {
                "value": "",
                "status": "missing",
                "source": "",
                "suggestion": f"Generation error: {str(e)[:80]}",
            }
            for f in all_fields
        }


def generate_full_manual(product_name, progress_callback=None):
    client = get_client()
    results = {}
    total = len(MANUAL_SECTIONS)
    for i, section in enumerate(MANUAL_SECTIONS):
        if progress_callback:
            progress_callback(i / total, f"Generating: {section['title']}...")
        results[section["id"]] = generate_section(client, product_name, section)
    if progress_callback:
        progress_callback(1.0, "Complete!")
    return results


def compute_stats(manual_data):
    total_req, filled_req, total_f, filled_f = 0, 0, 0, 0
    missing_critical, low_confidence = [], []
    for section in MANUAL_SECTIONS:
        for sub in section.get("subsections", []):
            for field in sub["fields"]:
                total_f += 1
                if field["required"]:
                    total_req += 1
                fd = manual_data.get(section["id"], {}).get(field["name"], {})
                status = fd.get("status", "missing")
                value = fd.get("value", "")
                if value and status != "missing":
                    filled_f += 1
                    if field["required"]:
                        filled_req += 1
                elif field["required"] and (not value or status == "missing"):
                    missing_critical.append({
                        "section": section["title"],
                        "field": field["label"],
                        "suggestion": fd.get("suggestion", ""),
                    })
                if status == "low_confidence":
                    low_confidence.append({
                        "section": section["title"],
                        "field": field["label"],
                        "value": value,
                        "source": fd.get("source", ""),
                    })
    return {
        "completeness_pct": round(filled_f / total_f * 100) if total_f else 0,
        "filled_fields": filled_f,
        "total_fields": total_f,
        "filled_required": filled_req,
        "total_required": total_req,
        "missing_critical": missing_critical,
        "low_confidence": low_confidence,
        "missing_count": len(missing_critical),
        "verify_count": len(low_confidence),
    }
