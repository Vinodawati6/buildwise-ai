from typing import Any, Dict, List, Optional
import httpx

from app.core.config import get_settings

settings = get_settings()

CONSTRUCTION_KB = [
    {
        "id": "kb_budget_35l",
        "tags": ["35", "lakh", "3bhk", "3-bedroom", "budget", "redesign", "reduce", "cost", "save", "expenses"],
        "title": "Budgeting a 3-Bedroom Home & Cost Optimization",
        "content": (
            "In Tier-1/Tier-2 Indian cities, a standard 3-BHK home requires roughly 1,350-1,650 sq ft built-up area. "
            "At an economy-to-standard benchmark of INR 1,800-2,150/sq ft, a 1,500 sq ft home estimates around INR 27-32.25 lakh "
            "for core construction (excluding land, heavy luxury interiors, and compound wall). To stay within INR 35 lakh: "
            "1) Cap built-up area around 1,450-1,550 sq ft with compact circulation (<13%), 2) Use AAC blocks to cut mortar & structural dead load, "
            "3) Adopt a simple rectangular column grid without cantilevered slabs, 4) Choose standard vitrified tiles and WPC frames instead of teak/marble."
        ),
    },
    {
        "id": "kb_cement_materials",
        "tags": ["cement", "steel", "sand", "quantity", "material", "bags", "tmt"],
        "title": "Material Quantity Estimation Thumb Rules (RCC Framed Residential)",
        "content": (
            "Indicative residential RCC construction thumb rules per sq ft of built-up area: "
            "Cement: ~0.40-0.45 bags (50 kg), TMT Steel (Fe550D): ~3.5-4.0 kg, M-Sand: ~1.8-2.0 cft, "
            "20mm Aggregate: ~1.35 cft. For example, a 1,800 sq ft G+1 house typically requires ~756 bags of cement and ~6.9 MT of steel. "
            "Exact quantities must come from the Structural Engineer's Bar Bending Schedule (BBS) and BOQ."
        ),
    },
    {
        "id": "kb_vastu_kitchen",
        "tags": ["vastu", "kitchen", "direction", "pooja", "bedroom", "entrance", "southeast", "agnes", "agni"],
        "title": "Traditional Vastu Guidance vs Engineering Safety",
        "content": (
            "According to traditional Vastu Shastra, Southeast (Agneya / Agni corner) is preferred for the kitchen, with Northwest as an accepted alternative. "
            "Traditional layout places the cooking hob so the cook faces East, and the sink in the kitchen's Northeast. "
            "Main entrances are traditionally favored in North, East, or Northeast; Master bedroom in Southwest; Pooja in Northeast. "
            "IMPORTANT: Treat Vastu as cultural preference — never compromise fire egress, chimney exhaust, structural column alignment, or sanitary hygiene."
        ),
    },
    {
        "id": "kb_flat_vs_house",
        "tags": ["flat", "house", "plot", "buy", "compare", "better", "locality", "affordable", "emi", "save"],
        "title": "Flat vs Independent House vs Plot Comparison",
        "content": (
            "A ready flat offers faster move-in (1-3 months), shared amenities, and RERA protection, but gives ~70-74% usable carpet area and ongoing society maintenance. "
            "Buying a plot and constructing gives ~85-90% usable carpet area, full customization, and land appreciation, but takes 10-14 months and requires active supervision plus ~6-8% stamp duty on plot purchase. "
            "Before starting construction, keep at least 20-25% equity + a 6-month household emergency reserve + 8-10% construction contingency."
        ),
    },
    {
        "id": "kb_foundation_timeline",
        "tags": ["foundation", "stage", "months", "time", "duration", "schedule", "purchase", "excavation", "soil"],
        "title": "Construction Timeline & Foundation Stage Procurement",
        "content": (
            "A typical G+1 residential build (1,500-2,200 sq ft) takes 10 to 14 months: Pre-construction & approvals (1.5-2.5 months), "
            "Excavation & Substructure (1.5 months), RCC Superstructure (2.5-3 months), Masonry & MEP (2 months), Plastering/Flooring/Interiors (3-4 months). "
            "During the foundation stage, procure: Soil investigation report, anti-termite chemical treatment, PCC aggregate (40mm/20mm), "
            "OPC 53/PPC cement, Fe550D TMT steel (8mm/10mm/12mm/16mm per BBS), M-sand, shuttering plywood, and waterproofing compound."
        ),
    },
]


def _retrieve_kb(query: str, top_k: int = 2) -> List[Dict[str, str]]:
    q_words = set(query.lower().replace("?", "").replace(",", "").split())
    scored = []
    for doc in CONSTRUCTION_KB:
        score = sum(2 for tag in doc["tags"] if tag in query.lower()) + len(q_words.intersection(set(doc["content"].lower().split())))
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:top_k]]


def _build_project_context(project: Optional[Any]) -> str:
    if not project:
        return "No active project selected."
    land = project.land_property
    req = project.building_requirement
    latest_cost = project.cost_estimates[-1] if project.cost_estimates else None
    latest_vastu = project.vastu_reports[-1] if project.vastu_reports else None

    parts = [
        f"Project: {project.project_name} ({project.project_type}) in {project.city}, {project.state}.",
        f"Budget: INR {project.available_budget:,.0f} | Current Savings: INR {project.current_savings:,.0f} | Monthly Income: INR {project.monthly_income:,.0f} | Floors: {project.floors}.",
    ]
    if land:
        parts.append(f"Land: {land.width_ft:.0f}x{land.length_ft:.0f} ft ({land.total_area_sqft:.0f} sqft), Orientation: {land.plot_orientation}, Ownership: {land.ownership_status}.")
    if req:
        parts.append(f"Requirements: {req.bedrooms} BHK, {req.bathrooms} baths, Built-up area target: {req.built_up_area_sqft:.0f} sqft, Style: {project.architectural_style}.")
    if latest_cost:
        parts.append(f"Latest Cost Estimate: INR {latest_cost.total_construction_cost:,.0f} (@ INR {latest_cost.cost_per_sqft:,.0f}/sqft, Quality: {latest_cost.construction_quality}).")
    if latest_vastu:
        parts.append(f"Latest Vastu Alignment Score: {latest_vastu.overall_score}/100.")
    return " ".join(parts)


async def generate_assistant_reply(
    query: str,
    language: str = "en",
    project: Optional[Any] = None,
) -> Dict[str, Any]:
    kb_hits = _retrieve_kb(query, top_k=2)
    project_ctx = _build_project_context(project)
    sources = [h["title"] for h in kb_hits]

    lang_instruction = {
        "en": "Respond in clear, structured English.",
        "kn": "Respond in clear Kannada (ಕನ್ನಡ) with key technical terms in English brackets.",
        "hi": "Respond in clear Hindi (हिन्दी) with key technical terms in English brackets.",
    }.get(language, "Respond in English.")

    system_prompt = (
        "You are BuildWise AI Architect, an intelligent construction planning assistant. "
        "Always distinguish clearly between: (1) General Information, (2) Indicative Estimates, and (3) Mandatory Licensed Engineering Advice. "
        f"{lang_instruction}\n\n"
        f"User Project Context: {project_ctx}\n\n"
        f"Verified Knowledge Snippets:\n" + "\n".join(f"- {h['title']}: {h['content']}" for h in kb_hits)
    )

    if settings.GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent"
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    url,
                    params={"key": settings.GEMINI_API_KEY},
                    json={
                        "contents": [{"parts": [{"text": f"{system_prompt}\n\nUser Question: {query}"}]}],
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "reply": text,
                        "sources": sources,
                        "provider_mode": f"Gemini API ({settings.GEMINI_MODEL}) + Project RAG",
                    }
        except Exception:
            pass

    if settings.OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": "gpt-4o-mini",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": query},
                        ],
                    },
                )
                if resp.status_code == 200:
                    text = resp.json()["choices"][0]["message"]["content"]
                    return {
                        "reply": text,
                        "sources": sources,
                        "provider_mode": "OpenAI API + Project RAG",
                    }
        except Exception:
            pass

    # Deterministic Local Construction RAG Fallback (supports en, kn, hi cleanly)
    bua = project.building_requirement.built_up_area_sqft if (project and project.building_requirement) else 1500.0
    cement_est = round(bua * 0.42)
    steel_est = round((bua * 3.85) / 1000, 2)
    budget_str = f"INR {project.available_budget:,.0f}" if project else "INR 35,00,000"
    city_str = project.city if project else "Bengaluru"

    kb_summary = "\n\n".join(f"**{h['title']}**\n{h['content']}" for h in kb_hits)

    if language == "kn":
        reply = (
            f"### BuildWise AI ವಾಸ್ತುಶಿಲ್ಪಿ ಸಲಹೆ ({city_str})\n\n"
            f"**ನಿಮ್ಮ ಯೋಜನೆಯ ಸಂದರ್ಭ:** {project_ctx}\n\n"
            f"**ಪ್ರಮುಖ ಅಂದಾಜು ಮಾಹಿತಿ:**\n"
            f"- {bua:.0f} ಚದರ ಅಡಿ ಕಟ್ಟಡಕ್ಕೆ ಅಂದಾಜು ~{cement_est} ಚೀಲ ಸಿಮೆಂಟ್ ಮತ್ತು ~{steel_est} MT TMT ಸ್ಟೀಲ್ ಬೇಕಾಗಬಹುದು.\n"
            f"- ನಿಮ್ಮ ಬಜೆಟ್ ({budget_str}) ಅನುಸಾರ ವೆಚ್ಚ ನಿಯಂತ್ರಿಸಲು AAC ಬ್ಲಾಕ್‌ಗಳು ಮತ್ತು ಸರಳ ಕಾಲಮ್ ಗ್ರಿಡ್ ಬಳಸಿ.\n\n"
            f"**ಸಂಗ್ರಹಿಸಿದ ಮಾರ್ಗದರ್ಶಿ:**\n{kb_summary}\n\n"
            f"> **ಸೂಚನೆ:** ಇದು ಪ್ರಾಥಮಿಕ ಅಂದಾಜು ಮಾತ್ರ. ಅಂತಿಮ ಸ್ಟ್ರಕ್ಚರಲ್ ವಿನ್ಯಾಸ, ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮತ್ತು ನಕ್ಷೆ ಮಂಜೂರಾತಿಗೆ ಪರವಾನಗಿ ಪಡೆದ ಎಂಜಿನಿಯರ್ ಸಲಹೆ ಪಡೆಯಿರಿ."
        )
    elif language == "hi":
        reply = (
            f"### BuildWise AI आर्किटेक्ट सलाह ({city_str})\n\n"
            f"**आपके प्रोजेक्ट का विवरण:** {project_ctx}\n\n"
            f"**प्रारंभिक अनुमान (Indicative Estimate):**\n"
            f"- लगभग {bua:.0f} वर्ग फुट निर्माण के लिए ~{cement_est} बैग सीमेंट और ~{steel_est} MT TMT स्टील की आवश्यकता हो सकती है।\n"
            f"- अपने बजट ({budget_str}) में रहने के लिए AAC ब्लॉक, सरल कॉलम ग्रिड और मानक फिनिश चुनें।\n\n"
            f"**ज्ञान आधार (RAG संदर्भ):**\n{kb_summary}\n\n"
            f"> **अस्वीकरण:** यह सामान्य जानकारी और प्रारंभिक अनुमान है। अंतिम स्ट्रक्चरल ड्राइंग, मिट्टी जांच और स्वीकृति के लिए लाइसेंस प्राप्त इंजीनियर से सत्यापन कराएँ।"
        )
    else:
        reply = (
            f"### BuildWise AI Architect Guidance ({city_str})\n\n"
            f"**Your Saved Project Context:** {project_ctx}\n\n"
            f"**Project-Specific Indicative Metrics:**\n"
            f"- Based on ~{bua:.0f} sq ft built-up area, indicative structural material demand is ~{cement_est} cement bags and ~{steel_est} MT Fe550D TMT steel.\n"
            f"- Target budget reference: {budget_str}.\n\n"
            f"**Relevant Knowledge Base Guidance:**\n{kb_summary}\n\n"
            f"> **Engineering Distinction:** Figures above are *indicative planning estimates* and general information—not a substitute for licensed structural engineering, geotechnical testing, or municipal sanction drawings."
        )

    return {
        "reply": reply,
        "sources": sources,
        "provider_mode": "Local Construction RAG Engine (Configure GEMINI_API_KEY for generative LLM responses)",
    }
