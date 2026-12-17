"""CSL (Calibo Semantic Layer) Ontology, Mapping, and Retriever Mode Validators."""

from __future__ import annotations

from typing import Any


def _detect_cycle(parent_map: dict[str, str | None]) -> list[str]:
    for start in parent_map:
        visited: list[str] = []
        cur: str | None = start
        while cur is not None:
            if cur in visited:
                cycle_start = visited.index(cur)
                return visited[cycle_start:] + [cur]
            visited.append(cur)
            cur = parent_map.get(cur)
    return []


def validate_ontology(ont: dict[str, Any]) -> dict[str, Any]:
    """Audit JSON-LD dialect, class hierarchy, types, duplicates, and 90%/85% coverage."""
    defects: list[str] = []

    ctx = ont.get("@context", {})
    if not isinstance(ctx, dict) or "@vocab" not in ctx:
        defects.append("JSON-LD dialect error: missing '@context.@vocab' URI.")

    classes = ont.get("classes", [])
    class_ids = [c["id"] for c in classes]

    if {"Customer", "Client"}.issubset(set(class_ids)):
        defects.append("Duplicate business class detected: both 'Customer' and 'Client' modeled.")

    parent_map = {c["id"]: c.get("parent") for c in classes}
    cycle = _detect_cycle(parent_map)
    if cycle:
        defects.append(f"Circular class hierarchy loop: {' -> '.join(cycle)}")

    for c in classes:
        if not c.get("mandatory_properties"):
            defects.append(f"Class '{c['id']}' has no mandatory_properties marked.")

    prop_types = ont.get("property_types", {})
    if prop_types.get("order_date") in {"xsd:string", "text", "str"}:
        defects.append("Wrong data type: 'order_date' stored as text instead of xsd:date.")

    for rel in ont.get("relationships", []):
        if rel.get("name") == "PLACES" and rel.get("domain") == "Product":
            defects.append("Reversed relationship direction: Product -[:PLACES]-> Order should be Customer -[:PLACES]-> Order.")

    expected_concepts = set(ont.get("domain_expert_concepts", []))
    covered_concepts = expected_concepts & set(class_ids)
    entity_coverage = round(100.0 * len(covered_concepts) / max(1, len(expected_concepts)), 1)

    expected_attrs = set(ont.get("expected_attributes", []))
    actual_attrs = {f"{c['id']}.{a}" for c in classes for a in c.get("attributes", [])}
    attribute_coverage = round(100.0 * len(expected_attrs & actual_attrs) / max(1, len(expected_attrs)), 1)

    rel_count = len(ont.get("relationships", []))
    relationship_density = round(rel_count / max(1, len(classes)), 2)

    passed = (
        entity_coverage >= 90.0
        and attribute_coverage >= 85.0
        and relationship_density >= 0.5
        and len(defects) == 0
    )

    return {
        "ontology_name": ont.get("ontology_name", "unnamed"),
        "entity_coverage_pct": entity_coverage,
        "attribute_coverage_pct": attribute_coverage,
        "relationship_density": relationship_density,
        "defects": defects,
        "thresholds": {"entity_coverage_min": 90.0, "attribute_coverage_min": 85.0},
        "ready_to_publish": passed,
    }


def evaluate_retriever_evidence(case: dict[str, Any]) -> dict[str, Any]:
    """Validate whether Graph/Cypher/Doc tabs and refusal states reflect expected behavior."""
    mode = case["mode"]
    ans = case["answer"].lower()
    has_g = case["has_graph"]
    has_c = case["has_cypher"]
    has_d = case["has_documents"]

    if "unable to retrieve" in ans and not has_g and not has_c and not has_d:
        status = "SERVER_RETRIEVAL_FAILURE"
        explanation = "Fluent refusal message with zero evidence tabs -> backend retrieval failed (not UI defect)."
    elif mode == "PlainRAG" and not has_g and not has_c and has_d:
        status = "PASS"
        explanation = "PlainRAG legitimately produces document chunks only (no graph or Cypher expected)."
    elif mode in {"GraphRAG", "HybridRAG"} and has_g and has_c:
        status = "PASS"
        explanation = f"{mode} produced required Knowledge Graph and Cypher evidence tabs."
    else:
        status = "EVIDENCE_MISMATCH_DEFECT"
        explanation = f"Evidence tabs ({has_g=}, {has_c=}, {has_d=}) violate {mode} contract."

    return {**case, "status": status, "explanation": explanation}
