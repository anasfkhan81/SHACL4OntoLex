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
@prefix owl: <http://www.w3.org/2002/07/owl#> .
"""

BASE = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "cat"@en ;
    ontolex:canonicalForm :form .

:form a ontolex:Form ;
    ontolex:writtenRep "cat"@en .
"""

CASES = [
    (
        "no_denotation",
        "",
        0, 0
    ),
    (
        "iri_denotation",
        ":entry ontolex:denotes :Cat .",
        0, 0
    ),
    (
        "blank_node_denotation",
        ":entry ontolex:denotes [] .",
        0, 0
    ),
    (
        "literal_denotation",
        ':entry ontolex:denotes "cat" .',
        1, 0
    ),
    (
        "multiple_denotations",
        """
        :entry ontolex:denotes :Cat, :Feline .
        """,
        0, 0
    ),
    (
        "denotation_of_owl_class",
        """
        :entry ontolex:denotes :Cat .
        :Cat a owl:Class .
        """,
        0, 0
    ),
    (
        "denotation_of_owl_property",
        """
        :entry ontolex:denotes :hasCat .
        :hasCat a owl:ObjectProperty .
        """,
        0, 0
    ),
    (
        "denotation_of_individual",
        """
        :entry ontolex:denotes :Felix .
        :Felix a owl:NamedIndividual .
        """,
        0, 0
    ),
    (
        "valid_inverse_denotation",
        """
        :Cat ontolex:isDenotedBy :entry .
        """,
        0, 0
    ),
    (
        "multiple_inverse_denotations",
        """
        :Cat ontolex:isDenotedBy :entry, :entry2 .

        :entry2 a ontolex:LexicalEntry ;
            rdfs:label "feline"@en ;
            ontolex:canonicalForm :form2 .

        :form2 a ontolex:Form ;
            ontolex:writtenRep "feline"@en .
        """,
        0, 0
    ),
    (
        "untyped_inverse_denotation",
        """
        :Cat ontolex:isDenotedBy :untypedEntry .
        """,
        1, 0
    ),
    (
        "literal_inverse_denotation",
        """
        :Cat ontolex:isDenotedBy "cat" .
        """,
        2, 0
    ),
    (
        "blank_node_inverse_denotation",
        """
        :Cat ontolex:isDenotedBy [
            a ontolex:LexicalEntry ;
            rdfs:label "cat"@en ;
            ontolex:canonicalForm [
                a ontolex:Form ;
                ontolex:writtenRep "cat"@en
            ]
        ] .
        """,
        0, 0
    ),
    (
        "explicit_inverse_assertions",
        """
        :entry ontolex:denotes :Cat .
        :Cat ontolex:isDenotedBy :entry .
        """,
        0, 0
    ),
    (
        "denotes_without_entry_typing",
        """
        :untypedResource ontolex:denotes :Cat .
        """,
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
def test_semantics(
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
