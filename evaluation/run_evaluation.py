"""Run a RAGAS evaluation when configured, with a deterministic local baseline."""

import json
import os
from pathlib import Path

from property_assistant.app import handle_question


def main() -> None:
    rows = [
        json.loads(line)
        for line in Path("evaluation/questions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    results = []
    for row in rows:
        response = handle_question(row["question"], "evaluation")
        results.append(
            {
                "question": row["question"],
                "citation_count": len(response.citations),
                "has_grounded_answer": bool(response.citations),
                "expected_intent": row.get("expected_intent"),
                "actual_intent": response.ticket_draft.intent if response.ticket_draft else None,
            }
        )
    output = Path("evaluation/results.json")
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"Saved baseline results to {output}")

    try:
        import ragas

        if os.getenv("RAGAS_ENABLED", "false").lower() == "true" and os.getenv("OPENAI_API_KEY"):
            from datasets import Dataset
            from ragas import evaluate
            from ragas.metrics import answer_relevancy, context_precision, faithfulness

            ragas_rows = []
            for row in rows:
                response = handle_question(row["question"], "ragas-evaluation")
                ragas_rows.append(
                    {
                        "user_input": row["question"],
                        "response": response.answer,
                        "retrieved_contexts": [citation.text for citation in response.citations],
                    }
                )
            scores = evaluate(
                Dataset.from_list(ragas_rows),
                metrics=[faithfulness, answer_relevancy, context_precision],
            )
            print("RAGAS scores:", scores)
        else:
            print(f"RAGAS {ragas.__version__} is installed; set RAGAS_ENABLED=true and OPENAI_API_KEY to run model-based metrics.")
    except ImportError:
        print("RAGAS is not installed; deterministic baseline completed.")


if __name__ == "__main__":
    main()
