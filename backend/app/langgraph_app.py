from __future__ import annotations

from app.domain.agent.graph import get_detection_graph


# LangGraph Studio / Agent Server entrypoint
detection_agent = get_detection_graph()
