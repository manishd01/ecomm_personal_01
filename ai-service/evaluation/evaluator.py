# ---------------------------------------------------------------------------------------

import time
from pathlib import Path

from evaluation.models import EvaluationDataset
from evaluation.cache import (
    load_evaluation_cache,
    calculate_knowledge_hash,
)
from evaluation.runner import evaluate_sample
from evaluation.reporting import (
    print_sample_result,
    print_final_report,
)

# ============================================================
# Load evaluation dataset
# ============================================================


def load_evaluation_dataset(
    path: str,
) -> EvaluationDataset:

    import json

    with Path(path).open(
        "r",
        encoding="utf-8",
    ) as file:

        data = json.load(file)

    return EvaluationDataset(samples=data)


# ============================================================
# Main
# ============================================================


if __name__ == "__main__":

    # --------------------------------------------------------
    # Configuration
    # --------------------------------------------------------

    TOP_K = 3

    dataset_path = Path(__file__).parent / "datasets" / "rag_eval.json"

    # --------------------------------------------------------
    # Load dataset
    # --------------------------------------------------------

    dataset = load_evaluation_dataset(dataset_path)

    print(f"Loaded {len(dataset.samples)} evaluation samples")

    # --------------------------------------------------------
    # Load cache
    # --------------------------------------------------------

    evaluation_cache = load_evaluation_cache()

    # --------------------------------------------------------
    # Calculate knowledge hash ONCE
    # --------------------------------------------------------

    knowledge_hash = calculate_knowledge_hash()

    print(f"Knowledge hash: {knowledge_hash[:12]}")

    # --------------------------------------------------------
    # Counters
    # --------------------------------------------------------

    cache_hits = 0
    cache_misses = 0

    # --------------------------------------------------------
    # Overall totals
    # --------------------------------------------------------

    totals = {
        "recall": 0.0,
        "precision": 0.0,
        "mrr": 0.0,
        "faithfulness": 0.0,
        "correctness": 0.0,
        "relevancy": 0.0,
        "retrieval_time": 0.0,
        "generation_time": 0.0,
        "evaluation_time": 0.0,
    }

    # ========================================================
    # Evaluate samples
    # ========================================================

    for sample in dataset.samples:

        print("\n" + "=" * 70)

        print(f"ID: {sample.id}")

        print(f"Question: {sample.question}")

        start_time = time.perf_counter()

        # ----------------------------------------------------
        # Evaluate one sample
        # ----------------------------------------------------

        result, cache_hit = evaluate_sample(
            sample=sample,
            top_k=TOP_K,
            knowledge_hash=knowledge_hash,
            evaluation_cache=evaluation_cache,
        )

        # ----------------------------------------------------
        # Cache statistics
        # ----------------------------------------------------

        if cache_hit:

            cache_hits += 1

        else:

            cache_misses += 1

        # ----------------------------------------------------
        # Accumulate metrics
        # ----------------------------------------------------

        totals["recall"] += result["recall"]

        totals["precision"] += result["precision"]

        totals["mrr"] += result["mrr"]

        totals["faithfulness"] += result["faithfulness"]

        totals["correctness"] += result["correctness"]

        totals["relevancy"] += result["relevancy"]

        totals["retrieval_time"] += result["retrieval_time"]

        totals["generation_time"] += result["generation_time"]

        totals["evaluation_time"] += result["evaluation_time"]

        # ----------------------------------------------------
        # Print sample result
        # ----------------------------------------------------

        print_sample_result(
            sample=sample,
            result=result,
            top_k=TOP_K,
            cache_hit=cache_hit,
        )

    # ========================================================
    # Final report
    # ========================================================

    sample_count = len(dataset.samples)

    print_final_report(
        totals=totals,
        sample_count=sample_count,
        top_k=TOP_K,
        cache_hits=cache_hits,
        cache_misses=cache_misses,
        knowledge_hash=knowledge_hash,
    )


# ------------------------------------------------------------------------------------------------------------

# import json
# import time
# import hashlib
# from pathlib import Path

# from pydantic import BaseModel, Field

# from app.rag import (
#     retrieve_relevant_documents,
#     generate_answer,
#     llm,
# )

# # ============================================================
# # Evaluation data models
# # ============================================================


# class EvaluationSample(BaseModel):
#     id: str
#     question: str
#     reference_answer: str
#     relevant_sources: list[str] = Field(default_factory=list)
#     expected: str


# class EvaluationDataset(BaseModel):
#     samples: list[EvaluationSample]


# # NEW
# KNOWLEDGE_DIR = Path("/app/knowledge")

# CACHE_DIR = Path(__file__).parent / "results"
# CACHE_FILE = CACHE_DIR / "evaluation_cache.json"

# EVALUATOR_VERSION = "v1"
# # ============================================================
# # Load evaluation dataset
# # ============================================================


# # ============================================================
# # Cache helpers
# # ============================================================

# # NEW


# def load_evaluation_cache() -> dict:

#     if not CACHE_FILE.exists():
#         return {}

#     try:
#         with CACHE_FILE.open("r", encoding="utf-8") as file:
#             return json.load(file)

#     except (json.JSONDecodeError, OSError):

#         print("WARNING: Could not load evaluation cache.")

#         return {}


# def save_evaluation_cache(cache: dict) -> None:

#     CACHE_DIR.mkdir(parents=True, exist_ok=True)

#     with CACHE_FILE.open("w", encoding="utf-8") as file:
#         json.dump(
#             cache,
#             file,
#             indent=2,
#         )


# # NEW
# def calculate_knowledge_hash() -> str:

#     hasher = hashlib.sha256()

#     if not KNOWLEDGE_DIR.exists():
#         return ""

#     for file_path in sorted(KNOWLEDGE_DIR.glob("*.md")):

#         hasher.update(file_path.name.encode("utf-8"))

#         with file_path.open("rb") as file:
#             hasher.update(file.read())

#     return hasher.hexdigest()


# # NEW
# def create_sample_cache_key(
#     sample,
#     knowledge_hash: str,
# ) -> str:

#     cache_input = {
#         "evaluator_version": EVALUATOR_VERSION,
#         "knowledge_hash": knowledge_hash,
#         "id": sample.id,
#         "question": sample.question,
#         "reference_answer": sample.reference_answer,
#         "relevant_sources": sample.relevant_sources,
#     }

#     cache_string = json.dumps(
#         cache_input,
#         sort_keys=True,
#     )

#     return hashlib.sha256(cache_string.encode("utf-8")).hexdigest()


# def load_evaluation_dataset(path: str) -> EvaluationDataset:

#     dataset_path = Path(path)

#     with dataset_path.open("r", encoding="utf-8") as file:
#         data = json.load(file)

#     return EvaluationDataset(samples=data)


# # ============================================================
# # Retrieval metrics
# # ============================================================


# def calculate_recall_at_k(
#     retrieved_sources: list[str],
#     relevant_sources: list[str],
# ) -> float:

#     if not relevant_sources:
#         return 0.0

#     retrieved = set(retrieved_sources)
#     relevant = set(relevant_sources)

#     hits = retrieved.intersection(relevant)

#     return len(hits) / len(relevant)


# def calculate_precision_at_k(
#     retrieved_sources: list[str],
#     relevant_sources: list[str],
# ) -> float:

#     if not retrieved_sources:
#         return 0.0

#     retrieved = set(retrieved_sources)
#     relevant = set(relevant_sources)

#     hits = retrieved.intersection(relevant)

#     return len(hits) / len(retrieved_sources)


# def calculate_mrr(
#     retrieved_sources: list[str],
#     relevant_sources: list[str],
# ) -> float:

#     relevant = set(relevant_sources)

#     for rank, source in enumerate(retrieved_sources, start=1):

#         if source in relevant:
#             return 1.0 / rank

#     return 0.0


# # ============================================================
# # Generate answer using the ACTUAL RAG generation function
# # ============================================================


# def generate_evaluation_answer(
#     question: str,
#     documents,
# ) -> str:

#     answer_chunks = []

#     for chunk in generate_answer(
#         question,
#         documents,
#     ):
#         answer_chunks.append(chunk)

#     return "".join(answer_chunks)


# # ============================================================
# # LLM-based generation evaluation
# # ============================================================


# def evaluate_generated_answer(
#     question: str,
#     generated_answer: str,
#     reference_answer: str,
#     context: str,
# ) -> dict:

#     evaluation_prompt = f"""
# You are evaluating an answer generated by a RAG system.

# Evaluate the generated answer using ONLY the information
# provided in the context and reference answer.

# QUESTION:
# {question}

# REFERENCE ANSWER:
# {reference_answer}

# RETRIEVED CONTEXT:
# {context}

# GENERATED ANSWER:
# {generated_answer}

# Evaluate these three metrics from 0.0 to 1.0:

# 1. faithfulness:
# Does the generated answer contain claims supported by the
# retrieved context?

# 2. correctness:
# How well does the generated answer match the reference answer?

# 3. relevancy:
# Does the generated answer directly answer the question
# without unnecessary information?

# Return ONLY valid JSON in this exact format:

# {{
#     "faithfulness": 0.0,
#     "correctness": 0.0,
#     "relevancy": 0.0
# }}

# Do not include markdown.
# Do not include explanations.
# """

#     response = llm.invoke(evaluation_prompt)

#     if isinstance(response.content, list):

#         content = "".join(
#             item.get("text", "") for item in response.content if isinstance(item, dict)
#         )

#     else:

#         content = response.content

#     try:

#         result = json.loads(content)

#         return {
#             "faithfulness": float(result.get("faithfulness", 0.0)),
#             "correctness": float(result.get("correctness", 0.0)),
#             "relevancy": float(result.get("relevancy", 0.0)),
#         }

#     except (json.JSONDecodeError, TypeError, ValueError):

#         print("WARNING: Could not parse generation evaluation response.")

#         return {
#             "faithfulness": 0.0,
#             "correctness": 0.0,
#             "relevancy": 0.0,
#         }


# # ============================================================
# # Main evaluation flow
# # ============================================================

# if __name__ == "__main__":

#     dataset_path = Path(__file__).parent / "datasets" / "rag_eval.json"

#     dataset = load_evaluation_dataset(dataset_path)

#     print(f"Loaded {len(dataset.samples)} evaluation samples")

#     TOP_K = 3

#     total_recall = 0.0
#     total_precision = 0.0
#     total_mrr = 0.0

#     total_faithfulness = 0.0
#     total_correctness = 0.0
#     total_relevancy = 0.0

#     total_retrieval_time = 0.0
#     total_generation_time = 0.0
#     total_evaluation_time = 0.0

#     # NEW
#     evaluation_cache = load_evaluation_cache()

#     cache_hits = 0
#     cache_misses = 0

#     for sample in dataset.samples:

#         print("\n" + "=" * 70)

#         print(f"ID: {sample.id}")
#         print(f"Question: {sample.question}")

#         # ====================================================
#         # CACHE CHECK
#         # ====================================================

#         cache_key = create_sample_cache_key(sample)

#         cached_result = evaluation_cache.get(cache_key)

#         if cached_result is not None:

#             # ==================================================
#             # CACHE HIT
#             # ==================================================

#             cache_hits += 1

#             print("CACHE HIT - Using previous evaluation result")

#             result = cached_result

#         else:

#             # ==================================================
#             # CACHE MISS
#             # ==================================================

#             cache_misses += 1

#             print("CACHE MISS - Running evaluation")

#             # ==================================================
#             # 1. RETRIEVAL
#             # ==================================================

#             retrieval_start = time.perf_counter()

#             ranked_documents = retrieve_relevant_documents(
#                 sample.question,
#                 top_n=TOP_K,
#             )

#             retrieval_time = time.perf_counter() - retrieval_start

#             retrieved_sources = [
#                 document.metadata.get("source", "")
#                 for document, score in ranked_documents
#             ]

#             documents = [document for document, score in ranked_documents]

#             # ==================================================
#             # 2. RETRIEVAL METRICS
#             # ==================================================

#             recall = calculate_recall_at_k(
#                 retrieved_sources,
#                 sample.relevant_sources,
#             )

#             precision = calculate_precision_at_k(
#                 retrieved_sources,
#                 sample.relevant_sources,
#             )

#             mrr = calculate_mrr(
#                 retrieved_sources,
#                 sample.relevant_sources,
#             )

#             # ==================================================
#             # 3. GENERATE ANSWER
#             # ==================================================

#             generation_start = time.perf_counter()

#             generated_answer = generate_evaluation_answer(
#                 sample.question,
#                 documents,
#             )

#             generation_time = time.perf_counter() - generation_start

#             # ==================================================
#             # 4. PREPARE CONTEXT
#             # ==================================================

#             context = "\n\n".join(document.page_content for document in documents)

#             # ==================================================
#             # 5. GENERATION EVALUATION
#             # ==================================================

#             evaluation_start = time.perf_counter()

#             generation_metrics = evaluate_generated_answer(
#                 question=sample.question,
#                 generated_answer=generated_answer,
#                 reference_answer=sample.reference_answer,
#                 context=context,
#             )

#             evaluation_time = time.perf_counter() - evaluation_start

#             faithfulness = generation_metrics["faithfulness"]
#             correctness = generation_metrics["correctness"]
#             relevancy = generation_metrics["relevancy"]

#             # ==================================================
#             # 6. TOTAL TIME
#             # ==================================================

#             total_time = retrieval_time + generation_time + evaluation_time

#             # ==================================================
#             # 7. CREATE RESULT
#             # ==================================================

#             result = {
#                 "retrieved_sources": retrieved_sources,
#                 "recall": recall,
#                 "precision": precision,
#                 "mrr": mrr,
#                 "generated_answer": generated_answer,
#                 "faithfulness": faithfulness,
#                 "correctness": correctness,
#                 "relevancy": relevancy,
#                 "retrieval_time": retrieval_time,
#                 "generation_time": generation_time,
#                 "evaluation_time": evaluation_time,
#                 "total_time": total_time,
#             }

#             # ==================================================
#             # 8. SAVE RESULT TO CACHE
#             # ==================================================

#             evaluation_cache[cache_key] = result

#             save_evaluation_cache(evaluation_cache)

#         # ====================================================
#         # USE RESULT
#         # ====================================================

#         retrieved_sources = result["retrieved_sources"]

#         recall = result["recall"]
#         precision = result["precision"]
#         mrr = result["mrr"]

#         generated_answer = result["generated_answer"]

#         faithfulness = result["faithfulness"]
#         correctness = result["correctness"]
#         relevancy = result["relevancy"]

#         retrieval_time = result["retrieval_time"]
#         generation_time = result["generation_time"]
#         evaluation_time = result["evaluation_time"]

#         total_time = result["total_time"]

#         # ====================================================
#         # ACCUMULATE TOTALS
#         # ====================================================

#         total_recall += recall
#         total_precision += precision
#         total_mrr += mrr

#         total_faithfulness += faithfulness
#         total_correctness += correctness
#         total_relevancy += relevancy

#         total_retrieval_time += retrieval_time
#         total_generation_time += generation_time
#         total_evaluation_time += evaluation_time

#         # ====================================================
#         # PRINT RESULT
#         # ====================================================

#         print("\nRetrieval")
#         print("-" * 30)

#         print(f"Expected sources: " f"{sample.relevant_sources}")

#         print(f"Retrieved sources: " f"{retrieved_sources}")

#         print(f"Recall@{TOP_K}: " f"{recall:.3f}")

#         print(f"Precision@{TOP_K}: " f"{precision:.3f}")

#         print(f"MRR: " f"{mrr:.3f}")

#         print("\nGeneration")
#         print("-" * 30)

#         print(f"Generated answer: " f"{generated_answer}")

#         print(f"Faithfulness: " f"{faithfulness:.3f}")

#         print(f"Correctness: " f"{correctness:.3f}")

#         print(f"Relevancy: " f"{relevancy:.3f}")

#         print("\nLatency")
#         print("-" * 30)

#         print(f"Retrieval: " f"{retrieval_time:.2f}s")

#         print(f"Generation: " f"{generation_time:.2f}s")

#         print(f"Evaluation: " f"{evaluation_time:.2f}s")

#         print(f"Total: " f"{total_time:.2f}s")

#     # ========================================================
#     # FINAL AVERAGES
#     # ========================================================

#     sample_count = len(dataset.samples)

#     average_recall = total_recall / sample_count
#     average_precision = total_precision / sample_count
#     average_mrr = total_mrr / sample_count

#     average_faithfulness = total_faithfulness / sample_count

#     average_correctness = total_correctness / sample_count

#     average_relevancy = total_relevancy / sample_count

#     average_retrieval_time = total_retrieval_time / sample_count

#     average_generation_time = total_generation_time / sample_count

#     average_evaluation_time = total_evaluation_time / sample_count

#     print("\n\n" + "=" * 70)
#     print("FINAL RAG EVALUATION")
#     print("=" * 70)

#     print("\nRetrieval")
#     print("-" * 30)

#     print(f"Recall@{TOP_K}: " f"{average_recall:.3f}")

#     print(f"Precision@{TOP_K}: " f"{average_precision:.3f}")

#     print(f"MRR: " f"{average_mrr:.3f}")

#     print("\nGeneration")
#     print("-" * 30)

#     print(f"Faithfulness: " f"{average_faithfulness:.3f}")

#     print(f"Correctness: " f"{average_correctness:.3f}")

#     print(f"Relevancy: " f"{average_relevancy:.3f}")

#     print("\nLatency")
#     print("-" * 30)

#     print(f"Average retrieval: " f"{average_retrieval_time:.2f}s")

#     print(f"Average generation: " f"{average_generation_time:.2f}s")

#     print(f"Average evaluation: " f"{average_evaluation_time:.2f}s")

#     print("\nSamples")
#     print("-" * 30)

#     print(f"Samples evaluated: {sample_count}")
