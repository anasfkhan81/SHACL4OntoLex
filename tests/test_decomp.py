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
@prefix decomp: <http://www.w3.org/ns/lemon/decomp#> .
@prefix synsem: <http://www.w3.org/ns/lemon/synsem#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""

BASE = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "blackbird"@en ;
    ontolex:canonicalForm :form .

:form a ontolex:Form ;
    ontolex:writtenRep "blackbird"@en .

:black a ontolex:LexicalEntry ;
    rdfs:label "black"@en ;
    ontolex:canonicalForm :blackForm .

:blackForm a ontolex:Form ;
    ontolex:writtenRep "black"@en .

:bird a ontolex:LexicalEntry ;
    rdfs:label "bird"@en ;
    ontolex:canonicalForm :birdForm .

:birdForm a ontolex:Form ;
    ontolex:writtenRep "bird"@en .

:component1 a decomp:Component .
:component2 a decomp:Component .
:component3 a decomp:Component .

:arg a synsem:SyntacticArgument .
:frame a synsem:SyntacticFrame .
"""

CASES = [

    # Subterms

    ("entry_without_subterms",
     "", 0, 0),

    ("valid_subterm",
     ":entry decomp:subterm :bird .", 0, 0),

    ("multiple_subterms",
     ":entry decomp:subterm :black, :bird .", 0, 0),

    ("untyped_subterm",
     ":entry decomp:subterm :untyped .", 1, 0),

    ("literal_subterm",
     ':entry decomp:subterm "bird" .', 1, 0),

    ("component_as_subterm",
     ":entry decomp:subterm :component1 .", 1, 0),

    # Constituents of lexical entries

    ("entry_without_constituents",
     "", 0, 0),

    ("valid_entry_constituent",
     ":entry decomp:constituent :component1 .", 0, 0),

    ("multiple_entry_constituents",
     """
     :entry decomp:constituent
         :component1, :component2 .
     """, 0, 0),

    ("untyped_entry_constituent",
     ":entry decomp:constituent :untyped .", 1, 0),

    ("literal_entry_constituent",
     ':entry decomp:constituent "black" .', 1, 0),

    # Constituents of components

    ("component_without_constituents",
     "", 0, 0),

    ("nested_component",
     """
     :component1 decomp:constituent :component2 .
     """, 0, 0),

    ("multiple_nested_components",
     """
     :component1 decomp:constituent
         :component2, :component3 .
     """, 0, 0),

    ("untyped_nested_component",
     """
     :component1 decomp:constituent :untyped .
     """, 1, 0),

    ("literal_nested_component",
     """
     :component1 decomp:constituent "black" .
     """, 1, 0),

    # Corresponding resources

    ("component_without_correspondence",
     "", 0, 0),

    ("corresponding_lexical_entry",
     ":component1 decomp:correspondsTo :black .", 0, 0),

    ("corresponding_syntactic_argument",
     ":component1 decomp:correspondsTo :arg .", 0, 0),

    ("corresponding_syntactic_frame",
     ":component1 decomp:correspondsTo :frame .", 0, 0),

    ("corresponding_untyped_resource",
     ":component1 decomp:correspondsTo :untyped .", 0, 0),

    ("corresponding_blank_node",
     ":component1 decomp:correspondsTo [] .", 0, 0),

    ("multiple_corresponding_resources",
     """
     :component1 decomp:correspondsTo :black, :arg .
     """, 0, 0),

    ("literal_correspondence",
     ':component1 decomp:correspondsTo "black" .', 1, 0),

    # Integrated decomposition

    ("complete_decomposition",
     """
     :entry decomp:subterm :black, :bird ;
            decomp:constituent :component1, :component2 .

     :component1 decomp:correspondsTo :black .
     :component2 decomp:correspondsTo :bird .
     """, 0, 0),
]


@pytest.fixture(scope="module")
def shapes_graph():
    return Graph().parse(SHAPES, format="turtle")


@pytest.mark.parametrize(
    "name, triples, expected_violations, expected_warnings",
    CASES,
    ids=[case[0] for case in CASES]
)
def test_decomp(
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
