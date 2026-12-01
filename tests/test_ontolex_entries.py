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
@prefix lexinfo: <http://www.lexinfo.net/ontology/3.0/lexinfo#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""

BASE = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "cat"@en .

:form1 a ontolex:Form ;
    ontolex:writtenRep "cat"@en .

:form2 a ontolex:Form ;
    ontolex:writtenRep "cats"@en .
"""

CASES = [
    (
        "canonical_form_only",
        ":entry ontolex:canonicalForm :form1 .",
        0, 0
    ),
    (
        "other_form_only",
        ":entry ontolex:otherForm :form1 .",
        0, 0
    ),
    (
        "generic_lexical_form_only",
        ":entry ontolex:lexicalForm :form1 .",
        0, 0
    ),
    (
        "canonical_and_other_form",
        """
        :entry ontolex:canonicalForm :form1 ;
               ontolex:otherForm :form2 .
        """,
        0, 0
    ),
    (
        "multiple_other_forms",
        ":entry ontolex:otherForm :form1, :form2 .",
        0, 0
    ),
    (
        "same_form_multiple_properties",
        """
        :entry ontolex:canonicalForm :form1 ;
               ontolex:lexicalForm :form1 .
        """,
        0, 0
    ),
    (
        "no_lexical_form",
        "",
        1, 0
    ),
    (
        "multiple_canonical_forms",
        ":entry ontolex:canonicalForm :form1, :form2 .",
        1, 0
    ),
    (
        "untyped_lexical_form",
        ":entry ontolex:lexicalForm :untypedForm .",
        1, 0
    ),
    (
        "literal_lexical_form",
        ':entry ontolex:lexicalForm "cat" .',
        2, 0
    ),
    (
        "blank_node_form",
        """
        :entry ontolex:lexicalForm [
            a ontolex:Form ;
            ontolex:writtenRep "cat"@en
        ] .
        """,
        0, 0
    ),
    (
        "no_part_of_speech",
        ":entry ontolex:canonicalForm :form1 .",
        0, 0
    ),
    (
        "one_part_of_speech",
        """
        :entry ontolex:canonicalForm :form1 ;
               lexinfo:partOfSpeech lexinfo:noun .
        """,
        0, 0
    ),
    (
        "multiple_parts_of_speech",
        """
        :entry ontolex:canonicalForm :form1 ;
               lexinfo:partOfSpeech
                   lexinfo:noun, lexinfo:verb .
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
def test_lexical_entry(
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
