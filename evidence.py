"""Transparent, deterministic theme extraction; not sentiment or causal inference."""
import re

THEMES = {
    "growth driver": {
        "Demand / volume": r"\b(?:demand|order backlog|shipment growth|volume growth)\b",
        "Pricing / mix": r"\b(?:price increases|pricing power|product mix|premium mix)\b",
        "Expansion": r"\b(?:capacity expansion|new markets|new product|market share gains)\b",
        "Efficiency": r"\b(?:cost savings|automation|productivity|operating leverage)\b",
    },
    "investment risk": {
        "Margin pressure": r"\b(?:input costs|margin pressure|wage inflation|discounting)\b",
        "Funding / rates": r"\b(?:higher rates|refinancing|interest expense|credit spreads)\b",
        "Regulation / trade": r"\b(?:tariffs|regulatory uncertainty|export controls)\b",
        "Execution / concentration": r"\b(?:supply disruption|customer concentration|execution risk|delays)\b",
    },
    "macro context": {
        "Monetary policy": r"\b(?:policy rate|rate cuts|rate hikes|central bank)\b",
        "Inflation / activity": r"\b(?:inflation|gdp growth|manufacturing pmi|unemployment)\b",
        "Currency / commodities": r"\b(?:exchange rates|currency depreciation|oil prices)\b",
    },
}


def extract(documents):
    """Return source-linked excerpt candidates from provided plaintext documents."""
    results = []
    for doc in documents:
        chunks = re.split(r"(?<=[.!?])\s+|\n+", doc["text"].strip())
        for index, chunk in enumerate(chunks, 1):
            for category, themes in THEMES.items():
                for theme, pattern in themes.items():
                    if re.search(pattern, chunk, re.IGNORECASE):
                        results.append({
                            "category": category, "theme": theme, "excerpt": chunk,
                            "source_id": doc["id"], "kind": doc["kind"],
                            "date": doc["date"], "passage": index,
                        })
    return results
