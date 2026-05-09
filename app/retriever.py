from app.embeddings import semantic_search


ROLE_KEYWORDS = {
    "java": "java backend spring boot developer programming",
    "python": "python backend api programming software engineer",
    "frontend": "javascript react angular css html ui",
    "data analyst": "sql analytics excel visualization reporting",
    "data scientist": "machine learning statistics python ai",
    "manager": "leadership communication personality management",
    "sales": "sales negotiation customer communication",
}


PERSONALITY_KEYWORDS = [
    "personality",
    "behavior",
    "leadership",
    "communication",
    "stakeholder",
    "teamwork",
]


COGNITIVE_KEYWORDS = [
    "aptitude",
    "problem solving",
    "analytical",
    "reasoning",
    "critical thinking",
]


def enhance_query(query):

    query_lower = query.lower()

    enhanced_query = query

    # role boosts
    for role, expansion in ROLE_KEYWORDS.items():

        if role in query_lower:
            enhanced_query += " " + expansion

    # personality intent
    for keyword in PERSONALITY_KEYWORDS:

        if keyword in query_lower:
            enhanced_query += " personality behavioral assessment"

    # cognitive intent
    for keyword in COGNITIVE_KEYWORDS:

        if keyword in query_lower:
            enhanced_query += " aptitude cognitive ability reasoning"

    # remote
    if "remote" in query_lower:
        enhanced_query += " remote online assessment"

    return enhanced_query


def calculate_boost(item, query_lower):

    boost = 0

    searchable_text = (
        str(item.get("name", "")) + " "
        + str(item.get("description", "")) + " "
        + str(item.get("test_type", "")) + " "
        + str(item.get("job_levels", ""))
    ).lower()

    important_keywords = [
        "java",
        "python",
        "developer",
        "software",
        "coding",
        "programming",
        "sql",
        "analytics",
        "leadership",
        "communication",
        "personality",
        "behavior",
        "cognitive",
        "aptitude",
        "manager",
        "stakeholder",
    ]

    for keyword in important_keywords:

        if keyword in query_lower:

            boost += 0.03

            if keyword in searchable_text:
                boost += 0.12

    # remote boost
    if "remote" in query_lower:

        if str(item.get("remote", "")).lower() == "yes":
            boost += 0.08

    return boost


def remove_duplicates(results):

    unique_results = []

    seen_names = set()

    for item in results:

        name = item.get("name", "").lower()

        if name not in seen_names:

            unique_results.append(item)

            seen_names.add(name)

    return unique_results


def search_assessments(query):

    enhanced_query = enhance_query(query)

    semantic_results = semantic_search(enhanced_query)

    query_lower = enhanced_query.lower()

    ranked_results = []

    for item in semantic_results:

        semantic_score = item.get("similarity_score", 0)

        boost_score = calculate_boost(item, query_lower)

        final_score = semantic_score + boost_score

        item["final_score"] = round(final_score, 3)

        # better threshold
        if final_score >= 0.30:
            ranked_results.append(item)

    # sort
    ranked_results = sorted(
        ranked_results,
        key=lambda x: x["final_score"],
        reverse=True
    )

    # remove duplicates
    ranked_results = remove_duplicates(ranked_results)

    # return max 10
    return ranked_results[:10]