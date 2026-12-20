"""AI-Based Resource Tagging helper for CompSciTrail learning materials."""

import re
from collections import Counter

# Curated Computing Science domain taxonomy for keyword matching
CS_TAXONOMY = {
    "python": ("python", "py", "django", "flask", "pip", "virtualenv"),
    "django": ("django", "drf", "queryset", "orm", "migrations", "manage.py"),
    "algorithms": ("algorithm", "algorithms", "sorting", "searching", "binary search", "greedy", "divide and conquer"),
    "data-structures": ("array", "linked list", "stack", "queue", "tree", "heap", "hash table", "graph", "data structure"),
    "dynamic-programming": ("dynamic programming", "memoization", "tabulation", "dp"),
    "recursion": ("recursion", "recursive", "base case", "backtracking"),
    "databases": ("database", "databases", "sql", "postgresql", "sqlite", "normalization", "index", "acid"),
    "rest-api": ("rest", "api", "endpoint", "http", "json", "serializer", "status code"),
    "security": ("authentication", "jwt", "token", "password", "hashing", "encryption", "rbac", "csrf"),
    "web-development": ("html", "css", "javascript", "react", "vite", "frontend", "responsive"),
    "operating-systems": ("process", "thread", "deadlock", "scheduling", "memory", "paging", "os"),
    "networking": ("tcp", "udp", "ip", "dns", "http", "osi", "socket", "routing"),
    "oop": ("object oriented", "oop", "class", "inheritance", "polymorphism", "encapsulation"),
    "complexity": ("big o", "time complexity", "space complexity", "asymptotic", "o(n)", "o(log n)"),
    "testing": ("unit test", "testing", "pytest", "apitestcase", "tdd", "assertion"),
    "ai-tagging": ("ai", "nlp", "tagging", "classification", "keyword", "machine learning"),
}

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "your", "are",
    "was", "were", "have", "has", "had", "not", "but", "can", "will", "how",
    "what", "when", "where", "which", "learn", "learning", "guide", "tutorial",
    "introduction", "overview", "using", "about", "step", "simple",
}


def generate_resource_tags(title="", summary="", content="", category_name="", max_tags=6):
    """Identify relevant CS tags from resource text using taxonomy + term frequency."""
    combined = " ".join([title or "", category_name or "", summary or "", content or ""]).lower()
    scores = Counter()

    for tag, keywords in CS_TAXONOMY.items():
        for kw in keywords:
            pattern = r"\b" + re.escape(kw) + r"\b" if kw.isalnum() else re.escape(kw)
            matches = len(re.findall(pattern, combined))
            if matches:
                # Weight title/category matches higher than body matches
                scores[tag] += matches

    # Fallback: extract high-frequency meaningful technical words if taxonomy matches are sparse
    if len(scores) < 3:
        tokens = re.findall(r"[a-z][a-z0-9\-]{2,}", combined)
        for token in tokens:
            if token not in STOPWORDS and token not in scores:
                scores[token] += 1

    return [tag for tag, _ in scores.most_common(max_tags)]


def recommend_related_resources(resource, candidates, limit=4):
    """Recommend next tutorials based on AI tag overlap and same category."""
    base_tags = set(t.lower() for t in (resource.tags or []))
    scored = []
    for item in candidates:
        if item.id == resource.id:
            continue
        item_tags = set(t.lower() for t in (item.tags or []))
        overlap = len(base_tags & item_tags)
        same_category_bonus = 1 if item.category_id == resource.category_id else 0
        score = overlap * 3 + same_category_bonus
        if score > 0:
            scored.append((score, item.view_count, item))
    scored.sort(key=lambda entry: (entry[0], entry[1]), reverse=True)
    return [entry[2] for entry in scored[:limit]]
