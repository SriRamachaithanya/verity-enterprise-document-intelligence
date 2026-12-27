"""Score the answer checker, and count how often real model answers pass it.

Run from the project root (Ollama must be running):  python -m evals.run_answer_evals
"""

import asyncio
import json
import tempfile
from pathlib import Path

import ollama

from evals.run_evals import HERE, build_index
from src.agent.answer_checker import check_answer, check_references
from src.agent.response_generator import DEFAULT_MODEL, OLLAMA_HOST, ResponseGenerator
from src.agent.models import ValidatedCitation


def score(cases: list[dict], passed: list[bool]) -> dict:
    bad = [p for c, p in zip(cases, passed) if not c["ok"]]
    good = [p for c, p in zip(cases, passed) if c["ok"]]
    return {
        "bad_answers_caught": f"{bad.count(False)}/{len(bad)}",
        "good_answers_wrongly_rejected": f"{good.count(False)}/{len(good)}",
    }


async def main() -> None:
    cases = json.loads((HERE / "answers.json").read_text())
    client = ollama.AsyncClient(host=OLLAMA_HOST)
    rules = [check_references(c["answer"], [c["source"]]) is None for c in cases]
    full = [await check_answer(client, DEFAULT_MODEL, c["answer"], [c["source"]]) is None
            for c in cases]
    report = {"rules_only": score(cases, rules), "rules_and_model": score(cases, full)}

    data = json.loads((HERE / "dataset.json").read_text())
    generator = ResponseGenerator()
    with tempfile.TemporaryDirectory() as tmp:
        _, search = build_index(Path(tmp), data["documents"])
        questions = [c["question"] for c in data["search"]] + data["unanswerable"]
        outcomes = []
        for question in questions:
            cites = [
                ValidatedCitation(
                    chunk_id=r.chunk_id, document_id=r.document_id,
                    document_name=r.document_name, locator=r.locator,
                    section_heading=r.section_heading, exact_text=r.content,
                    sha256_hash="", is_valid=True, validation_notes="",
                )
                for r in search.search(question, top_k=3)
            ]
            answer = await generator._generate_with_ollama(question, [], cites)
            outcomes.append(
                "rejected, quotes shown" if not answer
                else "said not found" if answer.startswith("The retrieved documents")
                else "model answer shown"
            )
    for name, chunk in (("answerable", outcomes[:15]), ("unanswerable", outcomes[15:])):
        report[f"live_{name}"] = {o: chunk.count(o) for o in sorted(set(chunk))}
    text = json.dumps(report, indent=2)
    print(text)
    (HERE / "results" / "answer_checks.json").write_text(text + "\n")


if __name__ == "__main__":
    asyncio.run(main())
