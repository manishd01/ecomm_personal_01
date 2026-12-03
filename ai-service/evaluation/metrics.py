# ============================================================
# Retrieval metrics
# ============================================================


def calculate_recall_at_k(
    retrieved_sources: list[str],
    relevant_sources: list[str],
) -> float:

    if not relevant_sources:

        return 0.0

    retrieved = set(retrieved_sources)

    relevant = set(relevant_sources)

    hits = retrieved.intersection(relevant)

    return len(hits) / len(relevant)


def calculate_precision_at_k(
    retrieved_sources: list[str],
    relevant_sources: list[str],
) -> float:

    if not retrieved_sources:

        return 0.0

    retrieved = set(retrieved_sources)

    relevant = set(relevant_sources)

    hits = retrieved.intersection(relevant)

    return len(hits) / len(retrieved_sources)


def calculate_mrr(
    retrieved_sources: list[str],
    relevant_sources: list[str],
) -> float:

    relevant = set(relevant_sources)

    for rank, source in enumerate(
        retrieved_sources,
        start=1,
    ):

        if source in relevant:

            return 1.0 / rank

    return 0.0
