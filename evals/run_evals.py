"""Score search and compliance judging on a labelled set.

Run from the project root:  python -m evals.run_evals
Uses a temporary database and index, so your real data/ folder is not touched.
"""

import argparse
import json
import tempfile
from collections import Counter
from pathlib import Path

from src.compliance.engine import ComplianceIntelligenceEngine
from src.compliance.llm_judge import LLMJudge
from src.indexing.embedding_service import get_embedding_service
from src.indexing.hybrid_search import HybridSearchEngine
from src.indexing.ingestion_pipeline import IngestionPipeline
from src.storage.db import DatabaseManager
from src.storage.faiss_store import FAISSVectorStore
from src.storage.seed_data import seed_baseline_data_if_empty

HERE = Path(__file__).parent


def build_index(root: Path, documents: dict[str, str]):
    """Ingest documents into a fresh store. Returns (db, search engine)."""
    root.mkdir(parents=True, exist_ok=True)
    db = DatabaseManager(db_path=root / "eval.db")
    db.initialize_schema()
    seed_baseline_data_if_empty(db)
    store = FAISSVectorStore(index_dir=root / "faiss")
    embed = get_embedding_service()
    pipeline = IngestionPipeline(db, store, embed, upload_dir=root / "uploads")
    for name, text in documents.items():
        path = root / f"{name}.txt"
        path.write_text(text)
        pipeline.ingest_document(path)
    return db, HybridSearchEngine(db, store, embed)


def eval_search(root: Path, data: dict) -> dict:
    _, search = build_index(root, data["documents"])
    ranks = []
    for case in data["search"]:
        names = [r.document_name for r in search.search(case["question"], top_k=5)]
        wanted = f"{case['doc']}.txt"
        ranks.append(names.index(wanted) + 1 if wanted in names else None)
    total = len(ranks)
    returned = sum(1 for q in data["unanswerable"] if search.search(q, top_k=5))
    return {
        "questions": total,
        "hit_at_1": round(sum(r == 1 for r in ranks) / total, 3),
        "hit_at_5": round(sum(r is not None for r in ranks) / total, 3),
        "mrr": round(sum(1 / r for r in ranks if r) / total, 3),
        "unanswerable_that_still_returned_passages": f"{returned}/{len(data['unanswerable'])}",
    }


def eval_compliance(root: Path, data: dict, judge) -> dict:
    results = []
    for case in data["compliance"]:
        db, search = build_index(root / case["id"], {case["id"]: case["text"]})
        engine = ComplianceIntelligenceEngine(db=db, hybrid_engine=search, judge=judge)
        got = engine.evaluate_framework("SOC2", requirement_id=case["control"], persist=False)[0]
        results.append({**case, "got": got.status, "correct": got.status == case["expected"]})
    by_kind = Counter(r["kind"] for r in results)
    right = Counter(r["kind"] for r in results if r["correct"])
    return {
        "cases": len(results),
        "accuracy": round(sum(r["correct"] for r in results) / len(results), 3),
        "correct_by_kind": {k: f"{right[k]}/{n}" for k, n in by_kind.items()},
        "false_covered": sum(r["got"] == "COVERED" and r["expected"] != "COVERED" for r in results),
        "wrong": [{k: r[k] for k in ("id", "expected", "got")} for r in results if not r["correct"]],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, help="also save the report as JSON")
    parser.add_argument("--judge", choices=["model", "rules"], default="model")
    parser.add_argument("--cases", default="dataset.json")
    args = parser.parse_args()
    judge = LLMJudge() if args.judge == "model" else None
    data = json.loads((HERE / args.cases).read_text())
    with tempfile.TemporaryDirectory() as tmp:
        report = {
            "search": eval_search(Path(tmp) / "search", data),
            "compliance": eval_compliance(Path(tmp) / "compliance", data, judge),
        }
    text = json.dumps(report, indent=2)
    print(text)
    if args.out:
        args.out.write_text(text + "\n")


if __name__ == "__main__":
    main()
