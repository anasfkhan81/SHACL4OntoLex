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
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
"""

BASE = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "cat"@en ;
    ontolex:canonicalForm :form ;
    ontolex:sense :sense .

:form a ontolex:Form ;
    ontolex:writtenRep "cat"@en .

:sense a ontolex:LexicalSense ;
    ontolex:reference :Cat .
"""

CASES = [
    (
        "no_usage_information",
        "",
        0, 0
    ),
    (
        "iri_usage",
        ":sense ontolex:usage :Informal .",
        0, 0
    ),
    (
        "blank_node_usage",
        ":sense ontolex:usage [] .",
        0, 0
    ),
    (
        "typed_usage_resource",
        """
        :sense ontolex:usage :Informal .
        :Informal a skos:Concept ;
            skos:prefLabel "informal"@en .
        """,
        0, 0
    ),
    (
        "usage_with_textual_description",
        """
        :sense ontolex:usage [
            rdfs:comment "Used in informal contexts"@en
        ] .
        """,
        0, 0
    ),
    (
        "multiple_usage_resources",
        """
        :sense ontolex:usage :Informal, :Regional .
        """,
        0, 0
    ),
    (
        "plain_literal_usage",
        ':sense ontolex:usage "informal" .',
        1, 0
    ),
    (
        "language_tagged_literal_usage",
        ':sense ontolex:usage "informal"@en .',
        1, 0
    ),
    (
        "usage_on_lexical_entry",
        ":entry ontolex:usage :Informal .",
        0, 0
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
def test_usage(
    shapes_graph,
    name,
    triples,
    expected_violations,
    expected_warnings
):
    data = Graph().parse(
        data=PREFIXES + BASE + triples,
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
