# NEW FILE: evaluation/reporting.py


def print_sample_result(
    sample,
    result: dict,
    top_k: int,
    cache_hit: bool,
):
    """
    Print evaluation results for one sample.
    """

    print(f"\nCache: {'HIT' if cache_hit else 'MISS'}")

    print("\n--- Retrieved Sources ---")

    for rank, source in enumerate(
        result["retrieved_sources"][:top_k],
        start=1,
    ):
        print(f"{rank}. {source}")

    print("\n--- Retrieval Metrics ---")

    print(f"Recall@{top_k}:    {result['recall']:.3f}")
    print(f"Precision@{top_k}: {result['precision']:.3f}")
    print(f"MRR:               {result['mrr']:.3f}")

    print("\n--- Generated Answer ---")

    print(result["generated_answer"])

    print("\n--- Generation Metrics ---")

    print(f"Faithfulness: {result['faithfulness']:.3f}")
    print(f"Correctness:  {result['correctness']:.3f}")
    print(f"Relevancy:    {result['relevancy']:.3f}")

    print("\n--- Latency ---")

    print(f"Retrieval:   {result['retrieval_time']:.2f}s")
    print(f"Generation:  {result['generation_time']:.2f}s")
    print(f"Evaluation:  {result['evaluation_time']:.2f}s")


def print_final_report(
    totals: dict,
    sample_count: int,
    top_k: int,
    cache_hits: int,
    cache_misses: int,
    knowledge_hash: str,
):
    """
    Print final evaluation summary.
    """

    if sample_count == 0:
        print("\nNo evaluation samples found.")
        return

    print("\n")
    print("=" * 70)
    print("FINAL RAG EVALUATION REPORT")
    print("=" * 70)

    print(f"\nSamples evaluated: {sample_count}")
    print(f"Cache hits:        {cache_hits}")
    print(f"Cache misses:      {cache_misses}")
    print(f"Knowledge hash:    {knowledge_hash[:12]}")

    print("\n--- Retrieval Metrics ---")

    print(f"Average Recall@{top_k}:    " f"{totals['recall'] / sample_count:.3f}")

    print(f"Average Precision@{top_k}: " f"{totals['precision'] / sample_count:.3f}")

    print(f"Average MRR:               " f"{totals['mrr'] / sample_count:.3f}")

    print("\n--- Generation Metrics ---")

    print(f"Average Faithfulness: " f"{totals['faithfulness'] / sample_count:.3f}")

    print(f"Average Correctness:  " f"{totals['correctness'] / sample_count:.3f}")

    print(f"Average Relevancy:    " f"{totals['relevancy'] / sample_count:.3f}")

    print("\n--- Average Latency ---")

    print(f"Retrieval:   " f"{totals['retrieval_time'] / sample_count:.2f}s")

    print(f"Generation:  " f"{totals['generation_time'] / sample_count:.2f}s")

    print(f"Evaluation:  " f"{totals['evaluation_time'] / sample_count:.2f}s")

    print("\n")
    print("=" * 70)
