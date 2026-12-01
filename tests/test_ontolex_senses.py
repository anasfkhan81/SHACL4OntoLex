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
@prefix synsem: <http://www.w3.org/ns/lemon/synsem#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""

ENTRY = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "cat"@en ;
    ontolex:canonicalForm :form .

:form a ontolex:Form ;
    ontolex:writtenRep "cat"@en .
"""

ENTRY2 = """
:entry2 a ontolex:LexicalEntry ;
    rdfs:label "feline"@en ;
    ontolex:canonicalForm :form2 .

:form2 a ontolex:Form ;
    ontolex:writtenRep "feline"@en .
"""

SENSE = """
:sense a ontolex:LexicalSense .
"""

REFERENCE = """
:sense ontolex:reference :Cat .
"""

ASSOCIATION = """
:entry ontolex:sense :sense .
"""

BASE = ENTRY + SENSE
VALID_SENSE = BASE + ASSOCIATION + REFERENCE

CASES = [
    (
        "association_through_sense",
        VALID_SENSE,
        0, 0
    ),
    (
        "association_through_isSenseOf",
        BASE + REFERENCE + """
        :sense ontolex:isSenseOf :entry .
        """,
        0, 0
    ),
    (
        "association_in_both_directions",
        VALID_SENSE + """
        :sense ontolex:isSenseOf :entry .
        """,
        0, 0
    ),
    (
        "sense_without_entry",
        BASE + REFERENCE,
        1, 0
    ),
    (
        "sense_with_two_entries",
        VALID_SENSE + ENTRY2 + """
        :entry2 ontolex:sense :sense .
        """,
        1, 0
    ),
    (
        "different_entries_inverse_paths",
        VALID_SENSE + ENTRY2 + """
        :sense ontolex:isSenseOf :entry2 .
        """,
        1, 0
    ),
    (
        "association_with_untyped_entry",
        BASE + REFERENCE + """
        :sense ontolex:isSenseOf :untypedEntry .
        """,
        1, 0
    ),
    (
        "association_with_literal",
        BASE + REFERENCE + """
        :sense ontolex:isSenseOf "cat" .
        """,
        2, 0
    ),
    (
        "association_with_blank_node_entry",
        SENSE + REFERENCE + """
        :sense ontolex:isSenseOf [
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
        "iri_reference",
        VALID_SENSE,
        0, 0
    ),
    (
        "blank_node_reference",
        BASE + ASSOCIATION + """
        :sense ontolex:reference [] .
        """,
        0, 0
    ),
    (
        "inverse_reference",
        BASE + ASSOCIATION + """
        :Cat ontolex:isReferenceOf :sense .
        """,
        0, 0
    ),
    (
        "reference_in_both_directions",
        VALID_SENSE + """
        :Cat ontolex:isReferenceOf :sense .
        """,
        0, 0
    ),
    (
        "missing_reference",
        BASE + ASSOCIATION,
        0, 1
    ),
    (
        "multiple_references",
        VALID_SENSE + """
        :sense ontolex:reference :Feline .
        """,
        1, 0
    ),
    (
        "multiple_inverse_references",
        BASE + ASSOCIATION + """
        :Cat ontolex:isReferenceOf :sense .
        :Feline ontolex:isReferenceOf :sense .
        """,
        1, 0
    ),
    (
        "different_direct_inverse_references",
        VALID_SENSE + """
        :Feline ontolex:isReferenceOf :sense .
        """,
        1, 0
    ),
    (
        "literal_reference",
        BASE + ASSOCIATION + """
        :sense ontolex:reference "cat" .
        """,
        1, 0
    ),
    (
        "entry_with_multiple_senses",
        VALID_SENSE + """
        :entry ontolex:sense :sense2 .

        :sense2 a ontolex:LexicalSense ;
            ontolex:reference :AnotherConcept .
        """,
        0, 0
    ),
    (
        "sense_property_untyped_value",
        ENTRY + """
        :entry ontolex:sense :untypedSense .
        """,
        1, 0
    ),
    (
        "sense_property_literal_value",
        ENTRY + """
        :entry ontolex:sense "cat" .
        """,
        2, 0
    ),
    (
        "isReferenceOf_ontomap",
        """
        :mapping a synsem:OntoMap .
        :Cat ontolex:isReferenceOf :mapping .
        """,
        0, 0
    ),
    (
        "isReferenceOf_untyped_value",
        """
        :Cat ontolex:isReferenceOf :untypedResource .
        """,
        1, 0
    ),
    (
        "isReferenceOf_literal_value",
        """
        :Cat ontolex:isReferenceOf "cat" .
        """,
        2, 0
    ),
    (
        "entry_without_senses",
        ENTRY,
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
def test_lexical_sense(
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
