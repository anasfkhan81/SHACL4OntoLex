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
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""

BASE = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "eat"@en ;
    ontolex:canonicalForm :form ;
    ontolex:sense :sense, :sense2 .

:form a ontolex:Form ;
    ontolex:writtenRep "eat"@en .

:sense a ontolex:LexicalSense ;
    ontolex:reference :Eating .

:sense2 a ontolex:LexicalSense ;
    ontolex:reference :Consumption .

:frame a synsem:SyntacticFrame .
:frame2 a synsem:SyntacticFrame .

:arg a synsem:SyntacticArgument .
:arg2 a synsem:SyntacticArgument .

:map a synsem:OntoMap .
:map2 a synsem:OntoMap .
"""

# Each case contains:
# name, additional RDF triples, violations, warnings

CASES = [

    # Syntactic behaviour

    ("no_syntactic_behaviour",
     "", 0, 0),

    ("valid_syntactic_behaviour",
     ":entry synsem:synBehavior :frame .", 0, 0),

    ("multiple_syntactic_frames",
     ":entry synsem:synBehavior :frame, :frame2 .", 0, 0),

    ("untyped_syntactic_frame",
     ":entry synsem:synBehavior :untyped .", 1, 0),

    ("literal_syntactic_frame",
     ':entry synsem:synBehavior "transitive" .', 2, 0),

    # Syntactic arguments

    ("empty_syntactic_frame",
     "", 0, 0),

    ("valid_syntactic_argument",
     ":frame synsem:synArg :arg .", 0, 0),

    ("multiple_syntactic_arguments",
     ":frame synsem:synArg :arg, :arg2 .", 0, 0),

    ("untyped_syntactic_argument",
     ":frame synsem:synArg :untyped .", 1, 0),

    ("literal_syntactic_argument",
     ':frame synsem:synArg "subject" .', 2, 0),

    # Ontological correspondence

    ("no_ontological_correspondence",
     "", 0, 0),

    ("valid_ontoCorrespondence",
     ":sense synsem:ontoCorrespondence :arg .", 0, 0),

    ("valid_isA",
     ":sense synsem:isA :arg .", 0, 0),

    ("valid_subjOfProp",
     ":sense synsem:subjOfProp :arg .", 0, 0),

    ("valid_objOfProp",
     ":sense synsem:objOfProp :arg .", 0, 0),

    ("multiple_correspondences",
     """
     :sense synsem:subjOfProp :arg ;
            synsem:objOfProp :arg2 .
     """, 0, 0),

    ("untyped_correspondence",
     ":sense synsem:ontoCorrespondence :untyped .", 1, 0),

    ("literal_correspondence",
     ':sense synsem:ontoCorrespondence "subject" .', 2, 0),

    ("ontomap_correspondence",
     ":map synsem:subjOfProp :arg .", 0, 0),

    ("invalid_ontomap_correspondence",
     ":map synsem:objOfProp :untyped .", 1, 0),

    # Ontology mappings

    ("no_ontology_mapping",
     "", 0, 0),

    ("valid_ontology_mapping",
     ":map synsem:ontoMapping :sense .", 0, 0),

    ("multiple_ontology_mappings",
     ":map synsem:ontoMapping :sense, :sense2 .", 0, 1),

    ("untyped_ontology_mapping",
     ":map synsem:ontoMapping :untyped .", 1, 0),

    ("literal_ontology_mapping",
     ':map synsem:ontoMapping "eating" .', 2, 0),

    # OntoMap references

    ("ontomap_without_reference",
     "", 0, 0),

    ("ontomap_direct_reference",
     ":map ontolex:reference :Eating .", 0, 0),

    ("ontomap_inverse_reference",
     ":Eating ontolex:isReferenceOf :map .", 0, 0),

    ("ontomap_reference_both_directions",
     """
     :map ontolex:reference :Eating .
     :Eating ontolex:isReferenceOf :map .
     """, 0, 0),

    ("ontomap_multiple_references",
     """
     :map ontolex:reference :Eating .
     :Consumption ontolex:isReferenceOf :map .
     """, 1, 0),

    ("ontomap_literal_reference",
     ':map ontolex:reference "eating" .', 1, 0),

    # Syntactic markers

    ("argument_without_marker",
     "", 0, 0),

    ("iri_marker",
     ":arg synsem:marker :marker .", 0, 0),

    ("blank_node_marker",
     ":arg synsem:marker [] .", 0, 0),

    ("multiple_markers",
     ":arg synsem:marker :marker1, :marker2 .", 0, 0),

    ("literal_marker",
     ':arg synsem:marker "to" .', 1, 0),

    # Submappings

    ("no_submapping",
     "", 0, 0),

    ("valid_submapping",
     ":map synsem:submap :map2 .", 0, 0),

    ("multiple_submappings",
     """
     :map3 a synsem:OntoMap .
     :map synsem:submap :map2, :map3 .
     """, 0, 0),

    ("untyped_submapping",
     ":map synsem:submap :untyped .", 1, 0),

    ("literal_submapping",
     ':map synsem:submap "mapping" .', 2, 0),

    # Optional arguments

    ("no_optionality_information",
     "", 0, 0),

    ("optional_argument_true",
     ":arg synsem:optional true .", 0, 0),

    ("optional_argument_false",
     ":arg synsem:optional false .", 0, 0),

    ("optional_argument_string",
     ':arg synsem:optional "true" .', 1, 0),

    ("optional_argument_integer",
     ":arg synsem:optional 1 .", 1, 0),

    ("conflicting_optionality",
     ":arg synsem:optional true, false .", 0, 1),

    # Semantic conditions

    ("no_semantic_conditions",
     "", 0, 0),

    ("valid_condition",
     ":sense synsem:condition :Condition .", 0, 0),

    ("blank_node_condition",
     ":sense synsem:condition [] .", 0, 0),

    ("valid_property_domain",
     ":sense synsem:propertyDomain :Animate .", 0, 0),

    ("valid_property_range",
     ":sense synsem:propertyRange :Food .", 0, 0),

    ("multiple_semantic_conditions",
     """
     :sense synsem:condition :Condition ;
            synsem:propertyDomain :Animate ;
            synsem:propertyRange :Food .
     """, 0, 0),

    ("literal_condition",
     ':sense synsem:condition "animate subject" .', 1, 0),
]


@pytest.fixture(scope="module")
def shapes_graph():
    return Graph().parse(SHAPES, format="turtle")


@pytest.mark.parametrize(
    "name, triples, expected_violations, expected_warnings",
    CASES,
    ids=[case[0] for case in CASES]
)
def test_synsem(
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
