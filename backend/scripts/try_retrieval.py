"""Quick CLI harness to inspect SOP retrieval across sample customer queries."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings  # noqa: E402
from app.retriever import retrieve  # noqa: E402

QUERIES = [
    "what happens if I don't turn up for my hot desk",
    "I lost my wallet in the building",
    "how do I collect my courier",
    "can I cancel a meeting room booking",
    "lunch booking cutoff",
    "can I park my car",
    "how do I print documents",
    "how do I leave and get my deposit back",
    "is there a gym",
    "parcel varala, enna pannanum",
]


def main() -> None:
    print(f"Using MAX_DISTANCE={settings.MAX_DISTANCE}\n")
    for query in QUERIES:
        print(f"=== QUERY: {query} ===")
        results = retrieve(query, k=4)
        if not results:
            print("  (no results within MAX_DISTANCE)\n")
            continue
        for idx, item in enumerate(results, start=1):
            preview = " ".join(item["text"].split()[:25])
            print(
                f"  {idx}. [{item['audience']}] {item['title']} | "
                f"{item['section_heading']} | dist={item['distance']:.4f}"
            )
            print(f"     {preview}...")
        print()


if __name__ == "__main__":
    main()
