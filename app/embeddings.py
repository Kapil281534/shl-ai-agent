import json
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# load embedding model
model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# load catalog
with open(
    "app/data/shl_catalog.json",
    "r",
    encoding="utf-8"
) as f:

    catalog = json.load(f)


# prepare searchable text
catalog_texts = []

for item in catalog:

    text = (
        str(item.get("name", "")) + " "
        + str(item.get("description", "")) + " "
        + str(item.get("test_type", "")) + " "
        + str(item.get("duration", "")) + " "
        + str(item.get("remote_testing", "")) + " "
        + str(item.get("adaptive_support", ""))
    )

    catalog_texts.append(text)


print("Generating embeddings...")


# generate embeddings
catalog_embeddings = model.encode(
    catalog_texts,
    show_progress_bar=True
)

print("Embeddings generated successfully.")


def semantic_search(query, top_k=10):

    query_embedding = model.encode([query])

    similarities = cosine_similarity(
        query_embedding,
        catalog_embeddings
    )[0]

    results = []

    for idx, score in enumerate(similarities):

        item = catalog[idx].copy()

        item["similarity_score"] = round(float(score), 2)

        results.append(item)

    # sort by similarity
    results = sorted(
        results,
        key=lambda x: x["similarity_score"],
        reverse=True
    )

    # filter low scores
    filtered_results = []

    for item in results:

        if item["similarity_score"] >= 0.20:
            filtered_results.append(item)

    return filtered_results[:top_k]