from __future__ import annotations

import argparse
from pathlib import Path


def _manual_mermaid() -> str:
    return """flowchart TD
    START([START]) --> planner[planner]
    planner -->|qr_inspector| qr_inspector[qr_inspector]
    planner -->|ocr_phishing| ocr_phishing[ocr_phishing]
    planner -->|official_document_checker| official_document_checker[official_document_checker]
    planner -->|pii_guard| pii_guard[pii_guard]
    planner -->|impersonation_checker| impersonation_checker[impersonation_checker]
    planner -->|text_rag_skill| text_rag_skill[text_rag_skill]
    planner -->|image_similarity_verifier| image_similarity_verifier[image_similarity_verifier]
    planner -->|document_review| document_review[document_review]
    planner -->|conflict_resolver| conflict_resolver[conflict_resolver]
    planner -->|final_judge| final_judge[final_judge]
    planner -->|end| END([END])
    qr_inspector --> planner
    ocr_phishing --> planner
    official_document_checker --> planner
    pii_guard --> planner
    impersonation_checker --> planner
    text_rag_skill --> planner
    image_similarity_verifier --> planner
    document_review --> planner
    conflict_resolver --> planner
    final_judge --> planner
    """


def export_mermaid() -> str:
    try:
        from app.domain.agent.graph import get_detection_graph
    except Exception:
        return _manual_mermaid()

    try:
        graph = get_detection_graph()
        if hasattr(graph, "get_graph"):
            drawable = graph.get_graph()
            if hasattr(drawable, "draw_mermaid"):
                return str(drawable.draw_mermaid())
    except Exception:
        pass
    return _manual_mermaid()


def main() -> None:
    parser = argparse.ArgumentParser(description="Export the full detection agent graph as Mermaid.")
    parser.add_argument(
        "--output",
        default=str(Path(__file__).resolve().parents[1] / "artifacts" / "agent_graph.mmd"),
        help="Output Mermaid file path.",
    )
    args = parser.parse_args()

    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(export_mermaid(), encoding="utf-8")
    print(f"Agent graph exported to: {output_path}")


if __name__ == "__main__":
    main()
