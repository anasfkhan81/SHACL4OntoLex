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

:entry2 a ontolex:LexicalEntry ;
    rdfs:label "feline"@en ;
    ontolex:canonicalForm :form2 ;
    ontolex:sense :sense2 .

:form2 a ontolex:Form ;
    ontolex:writtenRep "feline"@en .

:sense2 a ontolex:LexicalSense ;
    ontolex:reference :Cat .

:concept a ontolex:LexicalConcept .
:concept2 a ontolex:LexicalConcept .
"""

CASES = [
    # General permissiveness

    (
        "unlexicalized_concept",
        "",
        0, 0
    ),

    # ontolex:evokes

    (
        "valid_evokes",
        ":entry ontolex:evokes :concept .",
        0, 0
    ),
    (
        "multiple_evoked_concepts",
        ":entry ontolex:evokes :concept, :concept2 .",
        0, 0
    ),
    (
        "untyped_evoked_concept",
        ":entry ontolex:evokes :untyped .",
        1, 0
    ),
    (
        "literal_evoked_concept",
        ':entry ontolex:evokes "cat" .',
        2, 0
    ),
    (
        "blank_node_evoked_concept",
        """
        :entry ontolex:evokes [
            a ontolex:LexicalConcept
        ] .
        """,
        0, 0
    ),

    # ontolex:isEvokedBy

    (
        "valid_isEvokedBy",
        ":concept ontolex:isEvokedBy :entry .",
        0, 0
    ),
    (
        "multiple_evoking_entries",
        ":concept ontolex:isEvokedBy :entry, :entry2 .",
        0, 0
    ),
    (
        "untyped_evoking_entry",
        ":concept ontolex:isEvokedBy :untyped .",
        1, 0
    ),
    (
        "literal_evoking_entry",
        ':concept ontolex:isEvokedBy "cat" .',
        2, 0
    ),

    # ontolex:lexicalizedSense

    (
        "valid_lexicalized_sense",
        ":concept ontolex:lexicalizedSense :sense .",
        0, 0
    ),
    (
        "multiple_lexicalized_senses",
        """
        :concept ontolex:lexicalizedSense
            :sense, :sense2 .
        """,
        0, 0
    ),
    (
        "untyped_lexicalized_sense",
        ":concept ontolex:lexicalizedSense :untyped .",
        1, 0
    ),
    (
        "literal_lexicalized_sense",
        ':concept ontolex:lexicalizedSense "cat" .',
        2, 0
    ),

    # ontolex:isLexicalizedSenseOf

    (
        "valid_isLexicalizedSenseOf",
        ":sense ontolex:isLexicalizedSenseOf :concept .",
        0, 0
    ),
    (
        "multiple_isLexicalizedSenseOf",
        """
        :sense ontolex:isLexicalizedSenseOf
            :concept, :concept2 .
        """,
        0, 0
    ),
    (
        "untyped_isLexicalizedSenseOf",
        ":sense ontolex:isLexicalizedSenseOf :untyped .",
        1, 0
    ),
    (
        "literal_isLexicalizedSenseOf",
        ':sense ontolex:isLexicalizedSenseOf "cat" .',
        2, 0
    ),

    # ontolex:isConceptOf

    (
        "iri_isConceptOf",
        ":concept ontolex:isConceptOf :Cat .",
        0, 0
    ),
    (
        "blank_node_isConceptOf",
        ":concept ontolex:isConceptOf [] .",
        0, 0
    ),
    (
        "multiple_isConceptOf",
        ":concept ontolex:isConceptOf :Cat, :Feline .",
        0, 0
    ),
    (
        "literal_isConceptOf",
        ':concept ontolex:isConceptOf "cat" .',
        1, 0
    ),

    # ontolex:concept

    (
        "valid_concept",
        ":Cat ontolex:concept :concept .",
        0, 0
    ),
    (
        "multiple_concepts",
        ":Cat ontolex:concept :concept, :concept2 .",
        0, 0
    ),
    (
        "untyped_concept",
        ":Cat ontolex:concept :untyped .",
        1, 0
    ),
    (
        "literal_concept",
        ':Cat ontolex:concept "cat" .',
        2, 0
    ),

    # Explicit inverse relationships

    (
        "evokes_both_directions",
        """
        :entry ontolex:evokes :concept .
        :concept ontolex:isEvokedBy :entry .
        """,
        0, 0
    ),
    (
        "lexicalized_sense_both_directions",
        """
        :concept ontolex:lexicalizedSense :sense .
        :sense ontolex:isLexicalizedSenseOf :concept .
        """,
        0, 0
    ),

    # ontolex:ConceptSet

    (
        "valid_concept_set",
        """
        :set a ontolex:ConceptSet .
        :concept skos:inScheme :set .
        """,
        0, 0
    ),
    (
        "empty_concept_set",
        ":set a ontolex:ConceptSet .",
        1, 0
    ),
    (
        "concept_set_multiple_members",
        """
        :set a ontolex:ConceptSet .
        :concept skos:inScheme :set .
        :concept2 skos:inScheme :set .
        """,
        0, 0
    ),
    (
        "concept_set_only_skos_concept",
        """
        :set a ontolex:ConceptSet .
        :other a skos:Concept ;
            skos:inScheme :set .
        """,
        1, 0
    ),
    (
        "concept_set_mixed_membership",
        """
        :set a ontolex:ConceptSet .
        :concept skos:inScheme :set .
        :other a skos:Concept ;
            skos:inScheme :set .
        """,
        0, 0
    ),
    (
        "concept_in_multiple_sets",
        """
        :set1 a ontolex:ConceptSet .
        :set2 a ontolex:ConceptSet .
        :concept skos:inScheme :set1, :set2 .
        """,
        0, 0
    ),
    (
        "empty_generic_skos_scheme",
        ":scheme a skos:ConceptScheme .",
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
def test_lexical_concept(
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
