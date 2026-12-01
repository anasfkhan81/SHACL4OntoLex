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
@prefix vartrans: <http://www.w3.org/ns/lemon/vartrans#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""

BASE = """
:entry1 a ontolex:LexicalEntry ;
    rdfs:label "cat"@en ;
    ontolex:canonicalForm :form1 ;
    ontolex:sense :sense1 .

:form1 a ontolex:Form ;
    ontolex:writtenRep "cat"@en .

:sense1 a ontolex:LexicalSense ;
    ontolex:reference :Cat .

:entry2 a ontolex:LexicalEntry ;
    rdfs:label "gatto"@it ;
    ontolex:canonicalForm :form2 ;
    ontolex:sense :sense2 .

:form2 a ontolex:Form ;
    ontolex:writtenRep "gatto"@it .

:sense2 a ontolex:LexicalSense ;
    ontolex:reference :Cat .

:entry3 a ontolex:LexicalEntry ;
    rdfs:label "feline"@en ;
    ontolex:canonicalForm :form3 ;
    ontolex:sense :sense3 .

:form3 a ontolex:Form ;
    ontolex:writtenRep "feline"@en .

:sense3 a ontolex:LexicalSense ;
    ontolex:reference :Feline .

:concept1 a ontolex:LexicalConcept .
:concept2 a ontolex:LexicalConcept .
"""

GENERIC_RELATION = """
:relation a vartrans:LexicoSemanticRelation .
"""

VALID_RELATION = GENERIC_RELATION + """
:relation vartrans:relates :entry1, :entry2 .
"""

VALID_TRANSLATION = """
:translation a vartrans:Translation ;
    vartrans:source :sense1 ;
    vartrans:target :sense2 .
"""

CASES = [

    # Direct lexical relations

    ("no_lexical_relation",
     "", 0, 0),

    ("valid_lexical_relation",
     ":entry1 vartrans:lexicalRel :entry2 .", 0, 0),

    ("multiple_lexical_relations",
     """
     :entry1 vartrans:lexicalRel :entry2, :entry3 .
     """, 0, 0),

    ("untyped_lexical_relation_target",
     ":entry1 vartrans:lexicalRel :untyped .", 1, 0),

    ("literal_lexical_relation_target",
     ':entry1 vartrans:lexicalRel "gatto" .', 1, 0),

    # Direct sense relations

    ("valid_sense_relation",
     ":sense1 vartrans:senseRel :sense2 .", 0, 0),

    ("multiple_sense_relations",
     ":sense1 vartrans:senseRel :sense2, :sense3 .", 0, 0),

    ("untyped_sense_relation_target",
     ":sense1 vartrans:senseRel :untyped .", 1, 0),

    ("literal_sense_relation_target",
     ':sense1 vartrans:senseRel "gatto" .', 1, 0),

    # Direct translations

    ("valid_direct_translation",
     ":sense1 vartrans:translation :sense2 .", 0, 0),

    ("multiple_direct_translations",
     ":sense1 vartrans:translation :sense2, :sense3 .", 0, 0),

    ("untyped_direct_translation_target",
     ":sense1 vartrans:translation :untyped .", 1, 0),

    ("literal_direct_translation_target",
     ':sense1 vartrans:translation "gatto" .', 1, 0),

    # Direct conceptual relations

    ("valid_conceptual_relation",
     ":concept1 vartrans:conceptRel :concept2 .", 0, 0),

    ("untyped_conceptual_relation_target",
     ":concept1 vartrans:conceptRel :untyped .", 1, 0),

    ("literal_conceptual_relation_target",
     ':concept1 vartrans:conceptRel "cat" .', 1, 0),

    ("lexical_entry_as_conceptual_target",
     ":concept1 vartrans:conceptRel :entry1 .", 1, 0),

    # Translatable entries

    ("valid_translatableAs",
     ":entry1 vartrans:translatableAs :entry2 .", 0, 0),

    ("multiple_translatableAs",
     """
     :entry1 vartrans:translatableAs :entry2, :entry3 .
     """, 0, 0),

    ("untyped_translatableAs_target",
     ":entry1 vartrans:translatableAs :untyped .", 1, 0),

    ("literal_translatableAs_target",
     ':entry1 vartrans:translatableAs "gatto" .', 1, 0),

    # Generic reified relations

    ("generic_relation_with_relates",
     VALID_RELATION, 0, 0),

    ("generic_relation_with_source_target",
     GENERIC_RELATION + """
     :relation vartrans:source :entry1 ;
               vartrans:target :entry2 .
     """, 0, 0),

    ("generic_relation_redundant_assertions",
     VALID_RELATION + """
     :relation vartrans:source :entry1 ;
               vartrans:target :entry2 .
     """, 0, 0),

    ("generic_relation_without_endpoints",
     GENERIC_RELATION, 1, 0),

    ("generic_relation_one_endpoint",
     GENERIC_RELATION + """
     :relation vartrans:relates :entry1 .
     """, 1, 0),

    ("generic_relation_three_endpoints",
     GENERIC_RELATION + """
     :relation vartrans:relates :entry1, :entry2, :entry3 .
     """, 1, 0),

    ("generic_relation_identical_source_target",
     GENERIC_RELATION + """
     :relation vartrans:source :entry1 ;
               vartrans:target :entry1 .
     """, 1, 0),

    ("generic_relation_untyped_endpoint",
     GENERIC_RELATION + """
     :relation vartrans:relates :entry1, :untyped .
     """, 1, 0),

    ("generic_relation_literal_endpoint",
     GENERIC_RELATION + """
     :relation vartrans:relates :entry1, "gatto" .
     """, 1, 0),

    ("generic_relation_mixed_endpoint_classes",
     GENERIC_RELATION + """
     :relation vartrans:relates :entry1, :sense2 .
     """, 0, 0),

    # Specialised reified relations

    ("valid_reified_lexical_relation",
     """
     :relation a vartrans:LexicalRelation ;
         vartrans:relates :entry1, :entry2 .
     """, 0, 0),

    ("lexical_relation_with_sense_endpoint",
     """
     :relation a vartrans:LexicalRelation ;
         vartrans:relates :entry1, :sense2 .
     """, 1, 0),

    ("valid_reified_sense_relation",
     """
     :relation a vartrans:SenseRelation ;
         vartrans:relates :sense1, :sense2 .
     """, 0, 0),

    ("sense_relation_with_entry_endpoint",
     """
     :relation a vartrans:SenseRelation ;
         vartrans:relates :sense1, :entry2 .
     """, 1, 0),

    ("valid_reified_conceptual_relation",
     """
     :relation a vartrans:ConceptualRelation ;
         vartrans:relates :concept1, :concept2 .
     """, 0, 0),

    ("conceptual_relation_with_sense_endpoint",
     """
     :relation a vartrans:ConceptualRelation ;
         vartrans:relates :concept1, :sense2 .
     """, 1, 0),

    ("valid_terminological_relation",
     """
     :relation a vartrans:TerminologicalRelation ;
         vartrans:source :sense1 ;
         vartrans:target :sense2 .
     """, 0, 0),

    ("terminological_relation_with_entry_endpoint",
     """
     :relation a vartrans:TerminologicalRelation ;
         vartrans:source :sense1 ;
         vartrans:target :entry2 .
     """, 1, 0),

    ("valid_reified_translation",
     VALID_TRANSLATION, 0, 0),

    ("translation_with_entry_endpoint",
     """
     :translation a vartrans:Translation ;
         vartrans:source :sense1 ;
         vartrans:target :entry2 .
     """, 1, 0),

    # Relation categories

    ("relation_without_category",
     VALID_RELATION, 0, 0),

    ("relation_with_iri_category",
     VALID_RELATION + """
     :relation vartrans:category :Synonymy .
     """, 0, 0),

    ("relation_with_blank_node_category",
     VALID_RELATION + """
     :relation vartrans:category [] .
     """, 0, 0),

    ("relation_with_multiple_categories",
     VALID_RELATION + """
     :relation vartrans:category :Category1, :Category2 .
     """, 0, 0),

    ("relation_with_literal_category",
     VALID_RELATION + """
     :relation vartrans:category "synonymy" .
     """, 1, 0),

    # Translation sets

    ("empty_translation_set",
     ":set a vartrans:TranslationSet .", 0, 0),

    ("valid_translation_set",
     VALID_TRANSLATION + """
     :set a vartrans:TranslationSet ;
         vartrans:trans :translation .
     """, 0, 0),

    ("translation_set_multiple_members",
     VALID_TRANSLATION + """
     :translation2 a vartrans:Translation ;
         vartrans:source :sense2 ;
         vartrans:target :sense3 .

     :set a vartrans:TranslationSet ;
         vartrans:trans :translation, :translation2 .
     """, 0, 0),

    ("translation_set_untyped_member",
     """
     :set a vartrans:TranslationSet ;
         vartrans:trans :untyped .
     """, 1, 0),

    ("translation_set_literal_member",
     """
     :set a vartrans:TranslationSet ;
         vartrans:trans "translation" .
     """, 1, 0),
]


@pytest.fixture(scope="module")
def shapes_graph():
    return Graph().parse(SHAPES, format="turtle")


@pytest.mark.parametrize(
    "name, triples, expected_violations, expected_warnings",
    CASES,
    ids=[case[0] for case in CASES]
)
def test_vartrans(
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
