from app.retriever import search_assessments


OFF_TOPIC_KEYWORDS = [
    "salary",
    "legal",
    "lawyer",
    "court",
    "politics",
    "religion",
    "medical",
    "doctor",
    "weather",
    "movie",
    "song",
    "recipe",
]


COMPARE_KEYWORDS = [
    "compare",
    "difference",
    "vs",
    "versus",
]


REFINE_KEYWORDS = [
    "also",
    "add",
    "instead",
    "actually",
    "include",
]


def extract_user_messages(messages):

    user_messages = []

    for msg in messages:

        if msg.role == "user":
            user_messages.append(msg.content)

    return user_messages


def is_off_topic(query):

    query = query.lower()

    for word in OFF_TOPIC_KEYWORDS:

        if word in query:
            return True

    return False


def is_comparison_query(query):

    query = query.lower()

    for word in COMPARE_KEYWORDS:

        if word in query:
            return True

    return False


def is_refinement_query(query):

    query = query.lower()

    for word in REFINE_KEYWORDS:

        if word in query:
            return True

    return False


def needs_clarification(query, total_user_messages):

    query = query.lower()

    vague_queries = [
        "i need assessment",
        "need assessment",
        "hiring",
        "assessment",
        "test",
    ]

    # very vague short queries
    if len(query.split()) <= 2:
        return True

    # enough hiring context already present
    strong_keywords = [
        "developer",
        "engineer",
        "manager",
        "analyst",
        "java",
        "python",
        "sql",
        "communication",
        "stakeholder",
        "leadership",
        "frontend",
        "backend",
        "react",
        "data",
        "mid-level",
        "senior",
        "entry-level",
        "personality",
        "behavior",
        "aptitude",
        "cognitive",
    ]

    matched = 0

    for word in strong_keywords:

        if word in query:
            matched += 1

    # enough information -> no clarification
    if matched >= 3:
        return False

    # vague first turn
    if total_user_messages == 1:

        for vague in vague_queries:

            if vague == query.strip():
                return True

    return False


def build_combined_query(messages):

    user_messages = extract_user_messages(messages)

    return " ".join(user_messages)


def build_reasoning_reply(query, recommendations):

    query_lower = query.lower()

    recommendation_types = []

    # technical
    if any(word in query_lower for word in [
        "java",
        "python",
        "developer",
        "frontend",
        "backend",
        "software",
        "coding",
        "engineer",
        "react",
        "sql",
    ]):
        recommendation_types.append(
            "technical coding assessments"
        )

    # personality
    if any(word in query_lower for word in [
        "communication",
        "leadership",
        "stakeholder",
        "personality",
        "behavior",
        "teamwork",
    ]):
        recommendation_types.append(
            "personality and communication assessments"
        )

    # cognitive
    if any(word in query_lower for word in [
        "aptitude",
        "analytical",
        "problem solving",
        "reasoning",
        "cognitive",
    ]):
        recommendation_types.append(
            "cognitive and aptitude assessments"
        )

    # fallback
    if len(recommendation_types) == 0:
        recommendation_types.append(
            "role-relevant SHL assessments"
        )

    reasoning = ", ".join(recommendation_types)

    top_names = []

    for item in recommendations[:3]:

        if item.get("name"):
            top_names.append(item["name"])

    top_text = ", ".join(top_names)

    reply = (
        f"Based on your hiring requirements, I selected a combination of "
        f"{reasoning}. These assessments help evaluate candidates across "
        f"job-relevant skills, workplace behaviors, and overall role fit. "
        f"Recommended assessments include: {top_text}."
    )

    return reply


def generate_reply(messages):

    user_messages = extract_user_messages(messages)

    latest_query = user_messages[-1]

    combined_query = build_combined_query(messages)

    # -----------------------------------
    # OFF TOPIC
    # -----------------------------------
    if is_off_topic(latest_query):

        return {
            "reply": "I can only help with SHL assessment recommendations, assessment comparisons, and hiring-related assessment selection.",
            "recommendations": [],
            "end_of_conversation": False
        }

    # -----------------------------------
    # CLARIFICATION
    # -----------------------------------
    if needs_clarification(latest_query, len(user_messages)):

        return {
            "reply": "Could you share more details about the role, seniority level, required skills, or whether you need technical, cognitive, or personality assessments?",
            "recommendations": [],
            "end_of_conversation": False
        }

    # -----------------------------------
    # COMPARISON MODE
    # -----------------------------------
    if is_comparison_query(latest_query):

        comparison_results = search_assessments(latest_query)

        if len(comparison_results) >= 2:

            first = comparison_results[0]
            second = comparison_results[1]

            return {
                "reply": (
                    f"{first['name']} primarily evaluates "
                    f"{first.get('description', '')[:120]} "
                    f"while {second['name']} focuses more on "
                    f"{second.get('description', '')[:120]}."
                ),
                "recommendations": comparison_results[:2],
                "end_of_conversation": False
            }

    # -----------------------------------
    # SEARCH RECOMMENDATIONS
    # -----------------------------------
    recommendations = search_assessments(combined_query)

    # no results
    if len(recommendations) == 0:

        return {
            "reply": "No matching SHL assessments were found for your requirements.",
            "recommendations": [],
            "end_of_conversation": False
        }

    # top 10 only
    recommendations = recommendations[:10]

    # reasoning reply
    reasoning_reply = build_reasoning_reply(
        combined_query,
        recommendations
    )

    # refinement conversation
    if is_refinement_query(latest_query):

        return {
            "reply": (
                f"I updated the recommendations based on your new requirements. "
                f"{reasoning_reply}"
            ),
            "recommendations": recommendations,
            "end_of_conversation": False
        }

    return {
        "reply": reasoning_reply,
        "recommendations": recommendations,
        "end_of_conversation": True
    }