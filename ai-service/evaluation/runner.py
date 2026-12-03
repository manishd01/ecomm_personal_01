# REPLACE OLD: evaluation/runner.py

import time

from app.rag import retrieve_relevant_documents

from evaluation.cache import (
    create_sample_cache_key,
    save_evaluation_cache,
)

from evaluation.generation import (
    generate_evaluation_answer,
    evaluate_generated_answer,
)

from evaluation.metrics import (
    calculate_recall_at_k,
    calculate_precision_at_k,
    calculate_mrr,
)


def evaluate_sample(
    sample,
    top_k: int,
    knowledge_hash: str,
    evaluation_cache: dict,
):
    """
    Evaluate one RAG evaluation sample.

    Flow:
        1. Check cache
        2. Run actual RAG retrieval
        3. Calculate retrieval metrics
        4. Generate answer using retrieved documents
        5. Evaluate generated answer using LLM judge
        6. Save result to cache
    """

    # ---------------------------------------------------------
    # 1. CREATE CACHE KEY
    # ---------------------------------------------------------

    cache_key = create_sample_cache_key(
        sample,
        knowledge_hash,
    )

    # ---------------------------------------------------------
    # 2. CACHE HIT
    # ---------------------------------------------------------

    if cache_key in evaluation_cache:
        print("CACHE HIT")
        return evaluation_cache[cache_key], True

    print("CACHE MISS")

    # ---------------------------------------------------------
    # 3. RETRIEVAL
    # ---------------------------------------------------------

    retrieval_start = time.perf_counter()

    # IMPORTANT:
    # Your actual RAG function uses top_n internally.
    documents = retrieve_relevant_documents(
        sample.question,
    )

    retrieval_time = time.perf_counter() - retrieval_start

    # ---------------------------------------------------------
    # 4. NORMALIZE RETRIEVAL RESULT
    # ---------------------------------------------------------
    #
    # Your reranker returns tuples instead of plain Documents.
    #
    # Example:
    #     (Document(...), score)
    #
    # We extract the Document object before using metadata/page_content.
    # ---------------------------------------------------------

    normalized_documents = []

    for item in documents:

        if isinstance(item, tuple):
            document = item[0]
        else:
            document = item

        normalized_documents.append(document)

    # ---------------------------------------------------------
    # 5. EXTRACT SOURCE NAMES
    # ---------------------------------------------------------

    retrieved_sources = []

    for document in normalized_documents:

        source = document.metadata.get("source")

        if source:
            retrieved_sources.append(source)

    # ---------------------------------------------------------
    # 6. RETRIEVAL METRICS
    # ---------------------------------------------------------

    recall = calculate_recall_at_k(
        retrieved_sources[:top_k],
        sample.relevant_sources,
    )

    precision = calculate_precision_at_k(
        retrieved_sources[:top_k],
        sample.relevant_sources,
    )

    mrr = calculate_mrr(
        retrieved_sources[:top_k],
        sample.relevant_sources,
    )

    # ---------------------------------------------------------
    # 7. GENERATE ANSWER
    # ---------------------------------------------------------

    generation_start = time.perf_counter()

    generated_answer = generate_evaluation_answer(
        sample.question,
        normalized_documents,
    )

    generation_time = time.perf_counter() - generation_start

    # ---------------------------------------------------------
    # 8. BUILD CONTEXT FOR LLM EVALUATION
    # ---------------------------------------------------------

    context_parts = []

    for document in normalized_documents:

        source = document.metadata.get(
            "source",
            "unknown",
        )

        context_parts.append(f"Source: {source}\n" f"Content:\n{document.page_content}")

    context = "\n\n".join(context_parts)

    # ---------------------------------------------------------
    # 9. GENERATION EVALUATION
    # ---------------------------------------------------------

    evaluation_start = time.perf_counter()

    generation_metrics = evaluate_generated_answer(
        question=sample.question,
        generated_answer=generated_answer,
        reference_answer=sample.reference_answer,
        context=context,
    )

    evaluation_time = time.perf_counter() - evaluation_start

    # ---------------------------------------------------------
    # 10. BUILD RESULT
    # ---------------------------------------------------------

    result = {
        "retrieved_sources": retrieved_sources,
        "generated_answer": generated_answer,
        "recall": recall,
        "precision": precision,
        "mrr": mrr,
        "faithfulness": generation_metrics["faithfulness"],
        "correctness": generation_metrics["correctness"],
        "relevancy": generation_metrics["relevancy"],
        "retrieval_time": retrieval_time,
        "generation_time": generation_time,
        "evaluation_time": evaluation_time,
    }

    # ---------------------------------------------------------
    # 11. SAVE RESULT TO CACHE
    # ---------------------------------------------------------

    evaluation_cache[cache_key] = result

    save_evaluation_cache(evaluation_cache)

    return result, False
