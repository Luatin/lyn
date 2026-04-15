from __future__ import annotations

from typing import Any

from app.domain.agent.state import AgentState


def _risk_level_from_score(score: float) -> str:
    if score >= 0.75:
        return "high"
    if score >= 0.4:
        return "medium"
    if score > 0:
        return "low"
    return "info"


def _level_rank(level: str | None) -> int:
    return {"info": 0, "low": 1, "medium": 2, "high": 3}.get(str(level or "").lower(), 0)


def _pick_image_fraud_type(labels: list[str]) -> str | None:
    if any(label.startswith("impersonation_") for label in labels):
        return "impersonation_or_stolen_image"
    if any(label.startswith("qr_") for label in labels):
        return "suspicious_qr"
    if any(label.startswith("copy_") for label in labels):
        return "phishing_image"
    if any(label.startswith("pii_") for label in labels):
        return "sensitive_information_exposure"
    return None


def _merge_unique_strings(*groups: list[str]) -> list[str]:
    seen: set[str] = set()
    merged: list[str] = []
    for group in groups:
        for item in group:
            value = str(item).strip()
            if not value or value in seen:
                continue
            seen.add(value)
            merged.append(value)
    return merged


def _collect_skill_payloads(state: AgentState) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any] | None]:
    image_skills: list[dict[str, Any]] = []
    for key in ("qr_result", "ocr_result", "pii_result", "impersonation_result"):
        payload = state.get(key)
        if isinstance(payload, dict) and payload:
            image_skills.append(payload)

    text_skill = state.get("text_rag_result")
    if not isinstance(text_skill, dict):
        text_skill = None

    all_skills = list(image_skills)
    if text_skill and text_skill.get("status") != "skipped":
        all_skills.append(text_skill)

    return all_skills, image_skills, text_skill


def _collect_labels(skills: list[dict[str, Any]]) -> list[str]:
    labels: list[str] = []
    for skill in skills:
        for label in list(skill.get("labels") or []):
            if label not in labels:
                labels.append(label)
    return labels


def _collect_evidence(skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    evidence: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    for skill in skills:
        for item in list(skill.get("evidence") or []):
            key = (
                str(item.get("skill") or ""),
                str(item.get("title") or ""),
                str(item.get("detail") or ""),
            )
            if key in seen:
                continue
            seen.add(key)
            evidence.append(item)
    return evidence


def _build_module_trace(used_modules: list[str]) -> list[dict[str, Any]]:
    labels = {
        "supervisor": "总控分流",
        "qr_inspector": "二维码",
        "ocr_phishing": "图片 OCR",
        "pii_guard": "敏感信息",
        "impersonation_checker": "网图检索",
        "text_rag_skill": "文本 RAG",
        "final_judge": "综合裁决",
    }
    return [
        {
            "key": key,
            "label": labels.get(key, key),
            "status": "completed",
        }
        for key in used_modules
    ]


def _build_reasoning_graph(used_modules: list[str], risk_level: str, final_score: float, skill_count: int, evidence_count: int) -> dict[str, Any]:
    nodes: list[dict[str, Any]] = [
        {
            "id": "submission",
            "label": "提交材料",
            "kind": "input",
            "tone": "primary",
            "lane": 0,
            "order": 0,
            "strength": 0.72,
            "meta": {"skill_count": skill_count},
        }
    ]
    edges: list[dict[str, Any]] = []
    highlighted_path = ["submission"]
    order = 0

    for module in used_modules:
        if module in {"supervisor", "final_judge"}:
            continue
        order += 1
        node_id = module
        nodes.append(
            {
                "id": node_id,
                "label": {
                    "qr_inspector": "二维码",
                    "ocr_phishing": "OCR/话术",
                    "pii_guard": "敏感信息",
                    "impersonation_checker": "网图检索",
                    "text_rag_skill": "文本 RAG",
                }.get(module, module),
                "kind": "skill",
                "tone": "warning",
                "lane": 1,
                "order": order,
                "strength": 0.58,
                "meta": {},
            }
        )
        previous = highlighted_path[-1]
        edges.append(
            {
                "id": f"edge:{previous}:{node_id}",
                "source": previous,
                "target": node_id,
                "tone": "warning",
                "kind": "analysis",
                "weight": 0.56,
            }
        )
        highlighted_path.append(node_id)

    nodes.append(
        {
            "id": "final_judge",
            "label": "综合裁决",
            "kind": "risk",
            "tone": "danger" if risk_level == "high" else "warning" if risk_level == "medium" else "safe",
            "lane": 2,
            "order": order + 1,
            "strength": round(max(0.2, min(1.0, final_score)), 4),
            "meta": {
                "evidence_count": evidence_count,
                "risk_level": risk_level,
            },
        }
    )
    edges.append(
        {
            "id": f"edge:{highlighted_path[-1]}:final_judge",
            "source": highlighted_path[-1],
            "target": "final_judge",
            "tone": "warning",
            "kind": "decision",
            "weight": round(max(0.36, min(1.0, final_score)), 4),
        }
    )
    highlighted_path.append("final_judge")

    label_lookup = {str(node["id"]): str(node["label"]) for node in nodes}
    return {
        "nodes": nodes,
        "edges": edges,
        "highlighted_path": highlighted_path,
        "highlighted_labels": [label_lookup[node_id] for node_id in highlighted_path if node_id in label_lookup],
        "lane_labels": ["输入", "分析", "结论"],
        "summary_metrics": {
            "skill_count": skill_count,
            "evidence_count": evidence_count,
            "final_score": round(final_score * 100),
        },
    }


def _build_image_only_final_reason(evidence: list[dict[str, Any]], unsupported: list[str]) -> str:
    if evidence:
        titles = _merge_unique_strings([str(item.get("title") or "").strip() for item in evidence[:3]])
        base = f"图片分支命中了 {len(evidence)} 条证据。"
        if titles:
            base += f" 关键线索包括：{'、'.join(titles)}。"
    else:
        base = "当前没有命中高置信度图片风险证据。"
    if unsupported:
        base += f" 另外已上传但暂未实现分析的模态：{', '.join(unsupported)}。"
    return base


def run_final_judge(state: AgentState) -> dict[str, object]:
    skills, image_skills, text_skill = _collect_skill_payloads(state)
    labels = _collect_labels(skills)
    evidence = _collect_evidence(skills)
    recommendations = _merge_unique_strings(
        *[list(skill.get("recommendations") or []) for skill in skills],
    )
    unsupported = list(state.get("unsupported_modalities") or [])
    if unsupported:
        recommendations = _merge_unique_strings(
            recommendations,
            [f"已上传 {', '.join(unsupported)} 材料，但当前版本暂未实现对应分析能力。"],
        )

    image_max_score = max((float(skill.get("risk_score") or 0.0) for skill in image_skills), default=0.0)
    image_fraud_type = _pick_image_fraud_type(labels)

    text_payload: dict[str, Any] = {}
    if text_skill:
        raw_payload = text_skill.get("raw")
        if isinstance(raw_payload, dict):
            text_payload = dict(raw_payload.get("result_payload") or {})

    text_score = float(text_payload.get("confidence") or 0.0) if text_payload else 0.0
    final_score = max(text_score, image_max_score)

    if text_payload:
        risk_level = str(text_payload.get("risk_level") or _risk_level_from_score(final_score)).lower()
        image_level = _risk_level_from_score(image_max_score)
        if _level_rank(image_level) > _level_rank(risk_level):
            risk_level = image_level

        fraud_type = str(text_payload.get("fraud_type") or "").strip() or image_fraud_type
        if image_fraud_type and image_max_score >= text_score + 0.12:
            fraud_type = image_fraud_type

        summary = str(text_payload.get("summary") or "").strip() or "文本 RAG 已完成基础判断。"
        if image_skills and evidence:
            summary += f" 并额外结合图片分支补充了 {len(evidence)} 条证据。"

        final_reason = str(text_payload.get("final_reason") or "").strip()
        if image_skills:
            final_reason = (
                (final_reason + " " if final_reason else "")
                + _build_image_only_final_reason(evidence, unsupported)
            ).strip()

        stage_tags = _merge_unique_strings(
            list(text_payload.get("stage_tags") or []),
            ["agent_orchestrated", "first_stage_multimodal"],
        )
        hit_rules = list(text_payload.get("hit_rules") or [])
        rule_hits = list(text_payload.get("rule_hits") or [])
        extracted_entities = dict(text_payload.get("extracted_entities") or {})
        input_highlights = list(text_payload.get("input_highlights") or [])
        retrieved_evidence = list(text_payload.get("retrieved_evidence") or [])
        counter_evidence = list(text_payload.get("counter_evidence") or [])
        advice = _merge_unique_strings(list(text_payload.get("advice") or []), recommendations)
        need_manual_review = bool(text_payload.get("need_manual_review")) or bool(unsupported)
        llm_model = None
        if isinstance(text_skill, dict):
            raw_payload = text_skill.get("raw")
            if isinstance(raw_payload, dict):
                llm_model = raw_payload.get("llm_model")
        confidence = max(text_score, image_max_score)
    else:
        risk_level = _risk_level_from_score(final_score)
        fraud_type = image_fraud_type
        summary = (
            f"图片分支完成了 {len(image_skills)} 个专项检查，命中了 {len(evidence)} 条证据。"
            if evidence
            else "当前没有直接文本输入，系统已按图片分支完成首轮检测。"
        )
        if unsupported:
            summary += " 部分上传模态暂未分析。"
        final_reason = _build_image_only_final_reason(evidence, unsupported)
        stage_tags = ["agent_orchestrated", "image_branch", "first_stage_multimodal"]
        hit_rules = []
        rule_hits = []
        pii_payload = state.get("pii_result") or {}
        pii_raw = pii_payload.get("raw") if isinstance(pii_payload, dict) else None
        extracted_entities = {"pii_hits": list((pii_raw or {}).get("hits") or [])} if isinstance(pii_raw, dict) else {}
        input_highlights = [
            {
                "text": str(item.get("detail") or ""),
                "reason": str(item.get("title") or "图片风险线索"),
            }
            for item in evidence[:4]
            if str(item.get("detail") or "").strip()
        ]
        retrieved_evidence = []
        counter_evidence = []
        advice = list(recommendations)
        need_manual_review = bool(unsupported) or final_score < 0.4
        llm_model = None
        confidence = final_score

    risk_labels = list(labels)
    if text_payload:
        risk_labels = _merge_unique_strings(
            risk_labels,
            [f"text_rag_{str(text_payload.get('risk_level') or 'unknown').lower()}"],
        )

    used_modules = ["supervisor", *[str(skill.get("name") or "") for skill in skills if skill.get("name")], "final_judge"]
    module_trace = _build_module_trace(used_modules)
    reasoning_graph = _build_reasoning_graph(
        used_modules=used_modules,
        risk_level=risk_level,
        final_score=final_score,
        skill_count=len(skills),
        evidence_count=len(evidence),
    )

    result_detail = {
        "reasoning_graph": reasoning_graph,
        "reasoning_path": list(reasoning_graph.get("highlighted_labels") or []),
        "used_modules": used_modules,
        "module_trace": module_trace,
        "final_score": round(final_score * 100),
        "llm_used": bool(text_payload),
        "semantic_rule_used": bool(
            isinstance((text_skill or {}).get("raw"), dict)
            and ((text_skill or {}).get("raw") or {}).get("semantic_rule_used")
        ),
        "semantic_rule_model": (
            (((text_skill or {}).get("raw") or {}).get("result_payload") or {})
            .get("result_detail", {})
            .get("semantic_rule_model")
            if text_payload
            else None
        ),
        "risk_evidence": [str(item.get("title") or "") for item in evidence[:6] if str(item.get("title") or "").strip()],
        "counter_evidence": [
            str(item.get("reason") or "").strip()
            for item in counter_evidence[:4]
            if isinstance(item, dict) and str(item.get("reason") or "").strip()
        ],
        "supervisor_notes": list(state.get("routing_notes") or []),
        "unsupported_modalities": unsupported,
        "branches": {
            "text_rag_result": text_skill,
            "qr_result": state.get("qr_result"),
            "ocr_result": state.get("ocr_result"),
            "pii_result": state.get("pii_result"),
            "impersonation_result": state.get("impersonation_result"),
        },
    }

    return {
        "summary_result": {
            "status": "completed",
            "risk_level": risk_level,
            "fraud_type": fraud_type,
            "summary": summary,
            "final_reason": final_reason,
            "confidence": round(confidence, 4),
            "is_fraud": risk_level in {"medium", "high"},
            "risk_score": round(final_score, 4),
            "need_manual_review": need_manual_review,
            "stage_tags": stage_tags,
            "hit_rules": hit_rules,
            "rule_hits": rule_hits,
            "extracted_entities": extracted_entities,
            "input_highlights": input_highlights,
            "retrieved_evidence": retrieved_evidence,
            "counter_evidence": counter_evidence,
            "advice": advice,
            "risk_labels": risk_labels,
            "skills_triggered": skills,
            "evidence": evidence,
            "recommendations": recommendations,
            "llm_model": llm_model,
            "result_detail": result_detail,
            "rule_score": (
                (((text_skill or {}).get("raw") or {}).get("rule_score"))
                if text_skill
                else round(final_score * 100)
            ),
            "retrieval_query": (
                (((text_skill or {}).get("raw") or {}).get("retrieval_query"))
                if text_skill
                else None
            ),
        }
    }
