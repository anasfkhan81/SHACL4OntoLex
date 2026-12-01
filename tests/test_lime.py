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
@prefix lime: <http://www.w3.org/ns/lemon/lime#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""

BASE = """
:entry a ontolex:LexicalEntry ;
    rdfs:label "cat"@en ;
    ontolex:canonicalForm :form .

:form a ontolex:Form ;
    ontolex:writtenRep "cat"@en .

:entry2 a ontolex:LexicalEntry ;
    rdfs:label "feline"@en ;
    ontolex:canonicalForm :form2 .

:form2 a ontolex:Form ;
    ontolex:writtenRep "feline"@en .

:concept a ontolex:LexicalConcept ;
    skos:inScheme :conceptSet .

:conceptSet a ontolex:ConceptSet .

:lexicalizationSet a lime:LexicalizationSet .
:lexicalLinkset a lime:LexicalLinkset .
:conceptualizationSet a lime:ConceptualizationSet .
"""

LEXICON = """
:lexicon a lime:Lexicon .
"""

VALID_LEXICON = LEXICON + """
:lexicon lime:language "en" ;
    lime:entry :entry .
"""

CASES = [

    # 7.1 Lexicon membership

    ("valid_lexicon",
     VALID_LEXICON, 0, 0),

    ("empty_lexicon",
     LEXICON + ':lexicon lime:language "en" .',
     0, 1),

    ("lexicon_without_language",
     LEXICON + ":lexicon lime:entry :entry .",
     1, 0),

    ("lexicon_without_language_or_entries",
     LEXICON, 1, 1),

    ("lexicon_multiple_entries",
     VALID_LEXICON + ":lexicon lime:entry :entry2 .",
     0, 0),

    ("lexicon_untyped_member",
     VALID_LEXICON + ":lexicon lime:entry :untyped .",
     1, 0),

    ("lexicon_literal_member",
     VALID_LEXICON + ':lexicon lime:entry "cat" .',
     1, 0),

    ("lexicon_form_as_member",
     VALID_LEXICON + ":lexicon lime:entry :form .",
     1, 0),

    # 7.1 Lexicon language

    ("lexicon_string_language",
     VALID_LEXICON, 0, 0),

    ("lexicon_xsd_language",
     LEXICON + """
     :lexicon lime:entry :entry ;
         lime:language "en"^^xsd:language .
     """, 0, 0),

    ("lexicon_multiple_languages",
     VALID_LEXICON + ':lexicon lime:language "it" .',
     1, 0),

    ("lexicon_language_tagged_language",
     LEXICON + """
     :lexicon lime:entry :entry ;
         lime:language "English"@en .
     """, 1, 0),

    ("lexicon_iri_language",
     LEXICON + """
     :lexicon lime:entry :entry ;
         lime:language :English .
     """, 1, 0),

    ("lexicon_integer_language",
     LEXICON + """
     :lexicon lime:entry :entry ;
         lime:language 123 .
     """, 1, 0),

    ("lexicon_language_code_not_checked",
     LEXICON + """
     :lexicon lime:entry :entry ;
         lime:language "not-a-language-code" .
     """, 0, 0),

    # 7.1 Lexical entry counts

    ("lexicon_without_entry_count",
     VALID_LEXICON, 0, 0),

    ("lexicon_positive_entry_count",
     VALID_LEXICON + ":lexicon lime:lexicalEntries 1 .",
     0, 0),

    ("lexicon_zero_entry_count",
     VALID_LEXICON + ":lexicon lime:lexicalEntries 0 .",
     0, 0),

    ("lexicon_negative_entry_count",
     VALID_LEXICON + ":lexicon lime:lexicalEntries -1 .",
     1, 0),

    ("lexicon_decimal_entry_count",
     VALID_LEXICON + ":lexicon lime:lexicalEntries 1.5 .",
     1, 0),

    ("lexicon_string_entry_count",
     VALID_LEXICON + ':lexicon lime:lexicalEntries "1" .',
     2, 0),

    ("lexicon_multiple_entry_counts",
     VALID_LEXICON + ":lexicon lime:lexicalEntries 1, 2 .",
     0, 0),

    ("lexicon_count_not_reconciled",
     VALID_LEXICON + ":lexicon lime:lexicalEntries 100 .",
     0, 0),

    # 7.1 Linguistic catalogues

    ("lexicon_without_catalogue",
     VALID_LEXICON, 0, 0),

    ("lexicon_iri_catalogue",
     VALID_LEXICON + """
     :lexicon lime:linguisticCatalog :LexInfo .
     """, 0, 0),

    ("lexicon_blank_node_catalogue",
     VALID_LEXICON + """
     :lexicon lime:linguisticCatalog [] .
     """, 0, 0),

    ("lexicon_multiple_catalogues",
     VALID_LEXICON + """
     :lexicon lime:linguisticCatalog :LexInfo, :Other .
     """, 0, 0),

    ("lexicon_literal_catalogue",
     VALID_LEXICON + """
     :lexicon lime:linguisticCatalog "LexInfo" .
     """, 1, 0),

    # Language metadata on lexical entries

    ("entry_without_language",
     "", 0, 0),

    ("entry_string_language",
     ':entry lime:language "en" .', 0, 0),

    ("entry_xsd_language",
     ':entry lime:language "en"^^xsd:language .',
     0, 0),

    ("entry_multiple_languages",
     ':entry lime:language "en", "it" .', 0, 1),

    ("entry_invalid_language_datatype",
     ':entry lime:language "English"@en .', 1, 0),

    ("entry_language_mismatch_with_lexicon",
     VALID_LEXICON + ':entry lime:language "it" .',
     0, 0),

    # Language metadata on concept sets

    ("concept_set_without_language",
     "", 0, 0),

    ("concept_set_string_language",
     ':conceptSet lime:language "en" .', 0, 0),

    ("concept_set_multiple_languages",
     ':conceptSet lime:language "en", "it" .', 0, 0),

    ("concept_set_invalid_language",
     ':conceptSet lime:language "English"@en .',
     1, 0),

    # Language metadata on lexicalization sets

    ("lexicalization_set_without_language",
     "", 0, 0),

    ("lexicalization_set_string_language",
     ':lexicalizationSet lime:language "en" .',
     0, 0),

    ("lexicalization_set_xsd_language",
     """
     :lexicalizationSet lime:language "en"^^xsd:language .
     """, 0, 0),

    ("lexicalization_set_multiple_languages",
     """
     :lexicalizationSet lime:language "en", "it" .
     """, 0, 0),

    ("lexicalization_set_invalid_language",
     """
     :lexicalizationSet lime:language "English"@en .
     """, 1, 0),

    # Lexicalization model

    ("iri_lexicalization_model",
     """
     :lexicalizationSet lime:lexicalizationModel :OntoLex .
     """, 0, 0),

    ("blank_node_lexicalization_model",
     """
     :lexicalizationSet lime:lexicalizationModel [] .
     """, 0, 0),

    ("literal_lexicalization_model",
     """
     :lexicalizationSet lime:lexicalizationModel "OntoLex" .
     """, 1, 0),

    # Concept set statistics

    ("concept_set_without_count",
     "", 0, 0),

    ("concept_set_positive_count",
     ":conceptSet lime:concepts 1 .", 0, 0),

    ("concept_set_zero_count",
     ":conceptSet lime:concepts 0 .", 0, 0),

    ("concept_set_negative_count",
     ":conceptSet lime:concepts -1 .", 1, 0),

    ("concept_set_decimal_count",
     ":conceptSet lime:concepts 1.5 .", 1, 0),

    ("concept_set_string_count",
     ':conceptSet lime:concepts "1" .', 2, 0),

    # Integrated dataset descriptions

    ("complete_lexicalization_set",
     VALID_LEXICON + """
     :lexicalizationSet
         lime:lexiconDataset :lexicon ;
         lime:referenceDataset :Ontology ;
         lime:lexicalizationModel :OntoLex ;
         lime:language "en" ;
         lime:lexicalEntries 1 ;
         lime:references 1 ;
         lime:lexicalizations 1 ;
         lime:avgNumOfLexicalizations 1.0 .
     """, 0, 0),

    ("complete_lexical_linkset",
     """
     :lexicalLinkset
         lime:referenceDataset :Ontology ;
         lime:conceptualDataset :conceptSet ;
         lime:links 1 ;
         lime:avgNumOfLinks 1.0 .
     """, 0, 0),

    ("complete_conceptualization_set",
     VALID_LEXICON + """
     :conceptualizationSet
         lime:lexiconDataset :lexicon ;
         lime:conceptualDataset :conceptSet ;
         lime:conceptualizations 1 .
     """, 0, 0),
]


# 7.2 and 7.4: reference datasets

for subject in ["lexicalizationSet", "lexicalLinkset"]:
    for label, value, violations in [
        ("iri", ":Ontology", 0),
        ("blank_node", "[]", 0),
        ("literal", '"Ontology"', 1),
    ]:
        CASES.append((
            f"{subject}_reference_dataset_{label}",
            f":{subject} lime:referenceDataset {value} .",
            violations, 0
        ))


# 7.2 and 7.5: lexicon datasets

for subject in ["lexicalizationSet", "conceptualizationSet"]:
    for label, value, violations in [
        ("valid", ":lexicon", 0),
        ("untyped", ":untyped", 1),
        ("wrong_class", ":conceptSet", 1),
        ("literal", '"lexicon"', 1),
    ]:
        CASES.append((
            f"{subject}_lexicon_dataset_{label}",
            VALID_LEXICON +
            f":{subject} lime:lexiconDataset {value} .",
            violations, 0
        ))


# 7.4 and 7.5: conceptual datasets

for subject in ["lexicalLinkset", "conceptualizationSet"]:
    for label, value, violations in [
        ("valid", ":conceptSet", 0),
        ("untyped", ":untyped", 1),
        ("wrong_class", ":entry", 1),
        ("literal", '"concept set"', 1),
    ]:
        CASES.append((
            f"{subject}_conceptual_dataset_{label}",
            f":{subject} lime:conceptualDataset {value} .",
            violations, 0
        ))


# 7.3: partitions

for subject in ["lexicalizationSet", "lexicalLinkset"]:
    for label, value, violations in [
        ("lexicalization_set", ":partition1", 0),
        ("lexical_linkset", ":partition2", 0),
        ("wrong_class", ":conceptSet", 1),
        ("untyped", ":untyped", 1),
        ("literal", '"partition"', 1),
    ]:
        CASES.append((
            f"{subject}_partition_{label}",
            """
            :partition1 a lime:LexicalizationSet .
            :partition2 a lime:LexicalLinkset .
            """ +
            f":{subject} lime:partition {value} .",
            violations, 0
        ))


# 7.3: resource types

for subject in ["lexicalizationSet", "lexicalLinkset"]:
    for label, value, violations in [
        ("iri", ":ResourceClass", 0),
        ("blank_node", "[]", 0),
        ("literal", '"ResourceClass"', 1),
    ]:
        CASES.append((
            f"{subject}_resource_type_{label}",
            f":{subject} lime:resourceType {value} .",
            violations, 0
        ))


# 7.6: lexical statistics

STATISTICAL_SUBJECTS = [
    "lexicalizationSet",
    "lexicalLinkset",
    "conceptualizationSet",
]

COUNT_PROPERTIES = [
    "lexicalEntries",
    "references",
    "lexicalizations",
    "concepts",
    "links",
    "conceptualizations",
]

DECIMAL_PROPERTIES = [
    "avgNumOfLexicalizations",
    "avgNumOfLinks",
    "percentage",
    "avgAmbiguity",
    "avgSynonymy",
]

COUNT_VALUES = [
    ("positive", "10", 0),
    ("zero", "0", 0),
    ("negative", "-1", 1),
    ("decimal", "1.5", 1),
    ("string", '"10"', 2),
    ("iri", ":Number", 2),
]

DECIMAL_VALUES = [
    ("positive", "1.5", 0),
    ("zero", "0.0", 0),
    ("negative", "-1.5", 1),
    ("integer", "1", 1),
    ("string", '"1.5"', 2),
    ("double", "1.5E0", 1),
]

for subject in STATISTICAL_SUBJECTS:

    for prop in COUNT_PROPERTIES:
        for label, value, violations in COUNT_VALUES:
            CASES.append((
                f"{subject}_{prop}_{label}",
                f":{subject} lime:{prop} {value} .",
                violations, 0
            ))

    for prop in DECIMAL_PROPERTIES:
        for label, value, violations in DECIMAL_VALUES:
            CASES.append((
                f"{subject}_{prop}_{label}",
                f":{subject} lime:{prop} {value} .",
                violations, 0
            ))


@pytest.fixture(scope="module")
def shapes_graph():
    return Graph().parse(SHAPES, format="turtle")


@pytest.mark.parametrize(
    "name, triples, expected_violations, expected_warnings",
    CASES,
    ids=[case[0] for case in CASES]
)
def test_lime(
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

