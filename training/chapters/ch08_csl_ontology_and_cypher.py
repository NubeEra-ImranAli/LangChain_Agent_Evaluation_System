"""Module 08: CSL Validation — JSON-LD Ontology, Data Mapping, Cypher Clinic & Retriever Modes."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    section_header,
    stage_three_col_card,
    styled_table,
)
from styles import AMBER_ORANGE, NAVY_700, NAVY_900, RED_700, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=8,
            kicker="CSL · CALIBO SEMANTIC LAYER QA",
            depth_badge="High Depth  |  Ontology & Cypher",
            title="CSL Validation: Ontologies, Knowledge Graphs, Cypher & Retriever Modes",
            subtitle=(
                "Auditing JSON-LD dialects, 90%/85% coverage thresholds, async ontology states, idempotent ETL loads, "
                "Cypher correctness, and avoiding false defects between PlainRAG, GraphRAG, and HybridRAG."
            ),
            objective_html=(
                "Enterprise Semantic Layers turn tables and unstructured files into governed Knowledge Graphs (Neo4j / RDF / OWL). "
                "Without explicit CSL training, QEs either approve circular broken ontologies or file false bugs when PlainRAG "
                "omits Cypher and Graph tabs. This module translates CSL engineering into concrete QA verification rules."
            ),
            outcomes=[
                "Audit all 4 ontology creation routes (system-defined, upload, generate, data dictionary) &amp; product JSON-LD dialects.",
                "Verify Entity Coverage (&gt;=90%), Attribute Coverage (&gt;=85%), Relationship Density, and circular-loop freedom.",
                "Validate Data Mapping &amp; Loading (filehash, run_id, idempotent re-runs, zero orphans/duplicates).",
                "Differentiate valid PlainRAG (no graph/Cypher) from genuine GraphRAG/HybridRAG server-side retrieval failures.",
            ],
            styles=styles,
            theme_name="teal",
        )
    )

    story.extend(section_header("8.1", "CSL STAGE CARDS", "Stage-by-Stage CSL Validation (Ontology -> Mapping -> Query)", styles, tag_color=TEAL_700))
    story.extend(
        stage_three_col_card(
            "CSL STAGE 1 · ONTOLOGY: MODELLING BUSINESS CONCEPTS & JSON-LD DIALECT",
            [
                "Classes match domain concepts with zero missing entities &amp; zero duplicates ('Customer' vs 'Client').",
                "Properties declare correct data type (xsd:date not text), domain, range, and mandatory markers.",
                "Relationship arrows point cleanly in business direction with accurate cardinality (1:N vs N:1).",
                "Hierarchy contains ZERO circular loops (A -> B -> A) and follows valid JSON-LD product dialect.",
                "Lifecycle state understood: async generation moves Completed / In Progress / Failed within normal SLA.",
            ],
            [
                "<b>Entity Coverage:</b> modeled classes / domain expert concepts (<b>Gate &gt;= 90%</b>).",
                "<b>Attribute Coverage:</b> mapped attributes / expected attrs (<b>Gate &gt;= 85%</b>).",
                "<b>Relationship Density:</b> relationships per class (confirm non-sparse graph).",
                "<b>JSON-LD / OWL Validation:</b> zero product-dialect or Apache Jena schema errors.",
            ],
            [
                "Create 1 ontology via all 4 creation routes; upload an intentionally broken JSON-LD file to read error diagnostics.",
                "Seed 5 classic ontology defects: duplicate class, reversed arrow, missing mandatory prop, date-as-text, circular loop.",
                "Check generated coverage numbers against reference ontology thresholds (90% / 85%) before marking Ready to Publish.",
            ],
            styles,
            bar_color=TEAL_700,
        )
    )

    story.extend(
        stage_three_col_card(
            "CSL STAGE 2 · MAPPING & LOADING: SOURCE DATA INTO KNOWLEDGE GRAPH",
            [
                "Every source column maps to the exact ontology property with unit/currency/date conversions verified.",
                "Unmapped source columns carry explicit exclusion rationales.",
                "Source row counts match loaded graph nodes; dirty rows are rejected cleanly with reasons.",
                "Re-running the exact same load is idempotent (adds 0 duplicate nodes/edges).",
                "Incremental updates and deletes propagate cleanly with zero orphan nodes or dangling edges.",
            ],
            [
                "<b>Mapping Completeness:</b> mapped source fields / total fields.",
                "<b>Count Reconciliation:</b> source rows == loaded + rejected count.",
                "<b>Lineage Tracking:</b> Databricks Unity Catalog / S3 <code>filehash</code> &amp; <code>run_id</code>.",
                "<b>Graph Hygiene:</b> Duplicate entity count = 0; Orphan node count = 0.",
            ],
            [
                "Audit a mapping sheet seeded with 1 wrong target column, 1 day/month swapped date, and 1 unconverted currency.",
                "Load 3 files: clean, dirty (missing mandatory / special chars), and duplicates; verify counts &amp; reject logs.",
                "Load clean file twice and run incremental update/delete Cypher checks for orphans.",
            ],
            styles,
            bar_color=NAVY_700,
        )
    )

    story.extend(
        stage_three_col_card(
            "CSL STAGE 3 · SEMANTIC QUERY, CYPHER READING & RETRIEVER MODES",
            [
                "Generated Cypher uses exact node labels, relationship directions, and filters for lookup/filter/multi-hop/sum/exclusion.",
                "Returned graph rows match source DB ground truth with synonyms &amp; paraphrasing stable.",
                "Unanswerable queries refuse cleanly rather than inventing numbers outside returned rows.",
                "Retriever mode evidence tabs match contract: PlainRAG = Docs only; Graph/Hybrid = Graph + Cypher + (Docs).",
                "RBAC restricts confidential rows identically across GraphRAG &amp; HybridRAG.",
            ],
            [
                "<b>Cypher Structural Correctness:</b> valid label/direction accuracy rate across 10+ queries.",
                "<b>Result Match Rate:</b> exact row equivalence vs SQL/DB oracle.",
                "<b>Answer Accuracy &amp; Out-of-Scope Refusals:</b> grounded strictly in returned rows.",
                "<b>Silent Job Failure Detection:</b> separate job log failures from model quality defects.",
            ],
            [
                "<b>Cypher Reading Clinic:</b> inspect 10 generated Cypher queries — judge if they answer the prompt &amp; spot wrong arrows.",
                "<b>Retriever Mode Deep Dive:</b> run identical question across PlainRAG, GraphRAG, and HybridRAG; log 1 real defect per mode.",
                "Rename 1 ontology property/class and re-run regression suite to watch older queries break.",
            ],
            styles,
            bar_color=NAVY_900,
        )
    )

    story.extend(section_header("8.2", "AVOIDING FALSE DEFECTS", "PlainRAG vs. GraphRAG vs. HybridRAG Evidence Rules", styles, tag_color=AMBER_ORANGE))
    story.extend(
        styled_table(
            "Table 8.1 — Distinguishing Expected Product Behavior From Genuine Retrieval Defects",
            ["Retriever Mode", "Answer & Evidence Observed", "True QE Classification & Next Step"],
            [
                ["PlainRAG (Unstructured)", "Valid answer + Document Chunks tab; NO Graph tab, NO Cypher tab.", "<b>PASS (Expected Behavior)</b> — PlainRAG never queries Neo4j. Do NOT raise defect!"],
                ["HybridRAG (Structured/Mix)", "Valid answer + Graph tab + Cypher tab + Document tab.", "<b>PASS (Expected Behavior)</b> — Structured sources lock cleanly to HybridRAG."],
                ["GraphRAG / HybridRAG", "'Unable to retrieve information' + 0 Graph, 0 Cypher, 0 Docs.", "<b>FAIL (Server-Side Retrieval / Job Failure)</b> — Not a UI bug; inspect backend job logs!"],
                ["GraphRAG (Wrong Arrow)", "Cypher says &lt;-[:PLACES]- instead of -[:PLACES]-&gt; -> empty rows returned.", "<b>FAIL (Semantic Query Defect)</b> — Log wrong Cypher direction with screenshot evidence."],
            ],
            [0.22, 0.38, 0.40],
            styles,
            header_color=NAVY_900,
        )
    )

    story.append(
        code_block(
            "Verified Repo Output: python rag_evaluations/csl_ontology_and_cypher_eval.py",
            '''1) JSON-LD Ontology Validation Audit (Thresholds: Entity>=90%, Attribute>=85%):
   Ontology: SupportRefundOntology_v2 | Entity=100.0% | Attr=100.0% | RelDensity=0.8 | PublishReady=True
   Ontology: BrokenSupportOntology_v0 | Entity=60.0%  | Attr=28.6%  | RelDensity=0.25| PublishReady=False
      - DEFECT: JSON-LD dialect error: missing '@context.@vocab' URI.
      - DEFECT: Duplicate business class detected: both 'Customer' and 'Client' modeled.
      - DEFECT: Circular class hierarchy loop: Customer -> Client -> Customer
      - DEFECT: Wrong data type: 'order_date' stored as text instead of xsd:date.
      - DEFECT: Reversed relationship direction: Product -[:PLACES]-> Order.''',
            styles,
        )
    )
    story.append(PageBreak())
    return story
