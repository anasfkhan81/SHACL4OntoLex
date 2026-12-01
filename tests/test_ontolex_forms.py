from pathlib import Path

import pytest
from pyshacl import validate
from rdflib import Graph, Namespace

ROOT = Path(__file__).resolve().parents[1]
SHAPES = ROOT / "shapes" / "ontolex-shapes.ttl"

SH = Namespace("http://www.w3.org/ns/shacl#")

PREFIXES = """
@prefix : <https://example.org/test/> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""

FORM = """
:form a ontolex:Form .
"""

VALID_FORM = """
:form a ontolex:Form ;
    ontolex:writtenRep "colour"@en .
"""

VALID_ENTRY = VALID_FORM + """
:entry a ontolex:LexicalEntry ;
    rdfs:label "colour"@en ;
    ontolex:canonicalForm :form .
"""

CASES = [
    (
        "valid_written_rep",
        VALID_FORM,
        0, 0
    ),
    (
        "multiple_written_reps",
        FORM + """
        :form ontolex:writtenRep "colour"@en,
                                  "color"@en .
        """,
        0, 0
    ),
    (
        "written_reps_with_script_tags",
        FORM + """
        :form ontolex:writtenRep "Beograd"@sr-Latn,
                                  "\u0411\u0435\u043e\u0433\u0440\u0430\u0434"@sr-Cyrl .
        """,
        0, 0
    ),
    (
        "missing_written_rep",
        FORM,
        1, 0
    ),
    (
        "untagged_written_rep",
        FORM + ':form ontolex:writtenRep "colour" .',
        1, 0
    ),
    (
        "numerical_written_rep",
        FORM + ":form ontolex:writtenRep 123 .",
        1, 0
    ),
    (
        "iri_written_rep",
        FORM + ":form ontolex:writtenRep :colour .",
        1, 0
    ),
    (
        "phonetic_rep_only",
        FORM + """
        :form ontolex:phoneticRep "k\u028cl\u0259"@en-fonipa .
        """,
        1, 0
    ),
    (
        "valid_written_and_phonetic_rep",
        VALID_FORM + """
        :form ontolex:phoneticRep "k\u028cl\u0259"@en-fonipa .
        """,
        0, 0
    ),
    (
        "untagged_phonetic_rep",
        VALID_FORM + """
        :form ontolex:phoneticRep "k\u028cl\u0259" .
        """,
        1, 0
    ),
    (
        "multiple_phonetic_reps",
        VALID_FORM + """
        :form ontolex:phoneticRep
            "k\u028cl\u0259"@en-GB-fonipa,
            "k\u028cl\u0259r"@en-US-fonipa .
        """,
        0, 0
    ),
    (
        "valid_generic_rep",
        VALID_FORM + """
        :form ontolex:representation "colour"@en .
        """,
        0, 0
    ),
    (
        "untagged_generic_rep",
        VALID_FORM + """
        :form ontolex:representation "colour" .
        """,
        1, 0
    ),
    (
        "generic_rep_only",
        FORM + """
        :form ontolex:representation "colour"@en .
        """,
        1, 0
    ),
    (
        "no_morphological_pattern",
        VALID_ENTRY,
        0, 0
    ),
    (
        "iri_morphological_pattern",
        VALID_ENTRY + """
        :entry ontolex:morphologicalPattern :pattern .
        """,
        0, 0
    ),
    (
        "blank_node_morphological_pattern",
        VALID_ENTRY + """
        :entry ontolex:morphologicalPattern [] .
        """,
        0, 0
    ),
    (
        "literal_morphological_pattern",
        VALID_ENTRY + """
        :entry ontolex:morphologicalPattern "regular" .
        """,
        1, 0
    ),
    (
        "multiple_morphological_patterns",
        VALID_ENTRY + """
        :entry ontolex:morphologicalPattern
            :pattern1, :pattern2 .
        """,
        0, 1
    ),
    (
        "canonical_form_without_label",
        VALID_FORM + """
        :entry a ontolex:LexicalEntry ;
            ontolex:canonicalForm :form .
        """,
        0, 1
    ),
]


@pytest.fixture(scope="module")
def shapes_graph():
    return Graph().parse(SHAPES, format="turtle")


@pytest.mark.parametrize(
    "name, triples, expected_violations, expected_warnings",
    CASES,
    ids=[case[0] for case in CASES]
)
def test_form(
    shapes_graph,
    name,
    triples,
    expected_violations,
    expected_warnings
):
    data = Graph().parse(
        data=PREFIXES + triples,
        format="turtle"
    )

    conforms, report, report_text = validate(
        data_graph=data,
        shacl_graph=shapes_graph,
        inference="none",
        allow_warnings=False
    )

    violations = sum(
        1 for _ in report.subjects(
            SH.resultSeverity, SH.Violation
        )
    )

    warnings = sum(
        1 for _ in report.subjects(
            SH.resultSeverity, SH.Warning
        )
    )

    assert violations == expected_violations, report_text
    assert warnings == expected_warnings, report_text

    expected_conforms = (
        expected_violations == 0
        and expected_warnings == 0
    )

    assert conforms == expected_conforms, report_text
