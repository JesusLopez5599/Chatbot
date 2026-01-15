from __future__ import annotations

from difflib import get_close_matches
from typing import List, Optional

from app.services.store import CATALOG 


def suggest_products(query: str, limit: int = 3) -> List[str]:
    """
    Devuelve ids sugeridos por similitud de nombre.
    """
    q = (query or "").strip().lower()
    if not q:
        return []

    names = {p.name.lower(): p.id for p in CATALOG}
    matches = get_close_matches(q, list(names.keys()), n=limit, cutoff=0.45)
    return [names[m] for m in matches]


def pick_first_suggestion(query: str) -> Optional[str]:
    s = suggest_products(query, limit=1)
    return s[0] if s else None
