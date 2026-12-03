import hashlib
import json
from pathlib import Path

# ============================================================
# Configuration
# ============================================================

KNOWLEDGE_DIR = Path("/app/knowledge")

CACHE_DIR = Path(__file__).parent / "results"
CACHE_FILE = CACHE_DIR / "evaluation_cache.json"

# Change this when evaluation logic changes significantly.
EVALUATOR_VERSION = "v1"


# ============================================================
# Load cache
# ============================================================


def load_evaluation_cache() -> dict:

    if not CACHE_FILE.exists():
        return {}

    try:

        with CACHE_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):

        print("WARNING: Could not load evaluation cache.")

        return {}


# ============================================================
# Save cache
# ============================================================


def save_evaluation_cache(cache: dict) -> None:

    CACHE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with CACHE_FILE.open("w", encoding="utf-8") as file:

        json.dump(
            cache,
            file,
            indent=2,
        )


# ============================================================
# Knowledge hash
# ============================================================


def calculate_knowledge_hash() -> str:

    hasher = hashlib.sha256()

    if not KNOWLEDGE_DIR.exists():

        return ""

    for file_path in sorted(KNOWLEDGE_DIR.glob("*.md")):

        # Include filename.
        hasher.update(file_path.name.encode("utf-8"))

        # Include file contents.
        with file_path.open("rb") as file:

            hasher.update(file.read())

    return hasher.hexdigest()


# ============================================================
# Sample cache key
# ============================================================


def create_sample_cache_key(
    sample,
    knowledge_hash: str,
) -> str:

    cache_input = {
        "evaluator_version": EVALUATOR_VERSION,
        "knowledge_hash": knowledge_hash,
        "id": sample.id,
        "question": sample.question,
        "reference_answer": sample.reference_answer,
        "relevant_sources": sample.relevant_sources,
    }

    cache_string = json.dumps(
        cache_input,
        sort_keys=True,
    )

    return hashlib.sha256(cache_string.encode("utf-8")).hexdigest()
