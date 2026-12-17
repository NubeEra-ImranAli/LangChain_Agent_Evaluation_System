"""Modular chapter registry for the QE RAG & CSL Validation Training Manual."""

from chapters import (
    ch01_qe_mindset_shift,
    ch02_rag_and_csl_architecture,
    ch03_parsing_and_chunking_validation,
    ch04_embeddings_and_indexing,
    ch05_retrieval_metrics_and_labs,
    ch06_prompt_and_generation_deepeval,
    ch07_security_consistency_and_agents,
    ch08_csl_ontology_and_cypher,
    ch09_actionable_qe_checklists,
    ch10_repo_labs_and_reference,
)

CHAPTER_BUILDERS = [
    ch01_qe_mindset_shift.build_chapter,
    ch02_rag_and_csl_architecture.build_chapter,
    ch03_parsing_and_chunking_validation.build_chapter,
    ch04_embeddings_and_indexing.build_chapter,
    ch05_retrieval_metrics_and_labs.build_chapter,
    ch06_prompt_and_generation_deepeval.build_chapter,
    ch07_security_consistency_and_agents.build_chapter,
    ch08_csl_ontology_and_cypher.build_chapter,
    ch09_actionable_qe_checklists.build_chapter,
    ch10_repo_labs_and_reference.build_chapter,
]
