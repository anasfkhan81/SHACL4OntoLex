# SHACL4OntoLex: Technical implementation and evaluation report

**Status:** Research prototype — technical record, 1 December 2026  
**Repository:** [SHACL4OntoLex](https://github.com/anasfkhan81/SHACL4OntoLex)  
**Normative background:** OntoLex-lemon Community Report (10 May 2016); W3C SHACL Recommendation (2017).

## Contents

1. [Scope and evidence](#1-scope-and-evidence)
2. [Validation semantics and design](#2-validation-semantics-and-design)
3. [Implementation inventory](#3-implementation-inventory)
4. [OntoLex Core](#4-ontolex-core)
5. [Synsem](#5-synsem)
6. [Decomp](#6-decomp)
7. [Vartrans](#7-vartrans)
8. [LIME](#8-lime)
9. [Testing architecture](#9-testing-architecture)
10. [Repository and execution environment](#10-repository-and-execution-environment)
11. [Dataset validation pipeline](#11-dataset-validation-pipeline)
12. [Experimental results](#12-experimental-results)
13. [Comparison with alternative shapes](#13-comparison-with-alternative-shapes)
14. [Coverage audit](#14-coverage-audit)
15. [Technical limitations and research roadmap](#15-technical-limitations-and-research-roadmap)
16. [References](#16-references)
17. [Machine-extracted shape inventory](#17-machine-extracted-shape-inventory)

## 1. Scope and evidence

SHACL4OntoLex develops a validation profile for linguistic RDF represented using the five original OntoLex-lemon modules. The aim is not to establish a new ontology or an official conformance standard, but to make selected structural and lexicographic expectations executable, testable and open to empirical revision. The intended users include lexicographers, digital humanists, ontology engineers and maintainers of linguistic knowledge graphs.

This report distinguishes three evidence levels: (i) implementation facts checked against the locally available consolidated `ontolex-shapes-v1.ttl`; (ii) development and experimental results reported during the project, including the user's local test runs; and (iii) proposed improvements not yet implemented. The repository's current remote state, exact dependency versions, full test suite and original CHAMUçA input were not independently retrieved for this report. The local consolidated file is the reference snapshot for the constraint inventory, not a verified hash-identical copy of the remote HEAD. The detailed design notes (`SHACL4OntoLex.md`), updated README and available LIME test source provide supporting documentation. No claim is made that every module ontology has been independently audited against its formal axioms.

## 2. Validation semantics and design

### 2.1 OWL versus SHACL

OWL entailment concerns logical consequences of a graph and ontology under a specified semantics. SHACL evaluates selected focus nodes against explicit constraints. Under the open-world assumption, a missing lexical form need not imply an OWL inconsistency; an existential restriction may be satisfied by an unnamed individual in a model. SHACL `sh:minCount 1`, by contrast, requires a value reachable along the specified path in the validation graph. Likewise, OWL functionality can imply equality rather than report two syntactically distinct values as a data-quality problem. SHACL `sh:maxCount 1` counts distinct RDF value nodes and reports a failure when that count exceeds one.

These distinctions motivate a selective translation of requirements rather than a mechanical conversion of OWL axioms. The profile draws on formal axioms, prose guidelines and additional usability recommendations. The source of a constraint and its severity are separate decisions: an ontology-derived expectation may be a warning if strict enforcement would unnecessarily reject legitimate lexicographic resources.

### 2.2 Targeting and entailment

Most node shapes use `sh:targetClass`. Four use property-subject targeting: canonical form labels, `isDenotedBy`, `isReferenceOf`, and `concept`. These apply even when a subject has no explicit OntoLex type. The profile deliberately avoids a general domain-validation layer. Consequently, an untyped subject using an OntoLex predicate may escape a class-targeted check; this is a trade-off, not proof of validity.

The baseline runs pySHACL with `inference="none"`, without an externally supplied ontology graph. SHACL class checks nevertheless recognise subclass relationships present in the data graph according to SHACL's class semantics; disabling optional inference is not equivalent to requiring an exact asserted `rdf:type` triple in every case. Missing imported subclass axioms can therefore change which nodes are targeted and whether values satisfy class constraints. Explicit subclass targets are used for important Vartrans relation types to reduce this dependency.

### 2.3 Paths, value sets and severities

Alternative paths are encoded as RDF lists under `sh:alternativePath`; inverse paths use `sh:inversePath`. For a focus node x, an alternative path denotes the union of reachable RDF nodes, not a multiset of statements. A form linked via both `canonicalForm` and `lexicalForm` counts once. An entry–sense association represented in both directions likewise counts once. No materialisation of inverse assertions or OWL property chains is required for these specific checks.

`sh:Violation` marks a mandatory requirement of this profile; `sh:Warning` marks a recommendation. Warnings are not equivalent to linguistic errors. With `allow_warnings=False` and `allow_infos=False`, a report containing only warnings still has `sh:conforms false`. These options are held constant in the baseline. The profile uses SHACL Core, not SHACL-SPARQL, and does not close shapes against external predicates.

## 3. Implementation inventory

The reference file is Turtle with base IRI `https://example.org/shacl4ontolex/`. Named node shapes are extended in multiple blocks; RDF graph union combines their statements. Named property shapes are reused across targets. Most other property shapes and complex paths are blank nodes.

| Metric | Verified local snapshot |
|---|---:|
| RDF triples | 586 |
| Explicit node shapes | 23 |
| Distinct property shapes referenced by `sh:property` | 64 |
| `sh:property` links (including reuse) | 74 |
| Property shapes with violation severity | 56 |
| Property shapes with warning severity | 8 |

These counts are not counts of independent constraint components or runtime checks. A property shape may combine datatype, cardinality and node-kind constraints, and may be evaluated for many focus nodes or through several parent shapes. Appendix 17 provides a machine-extracted inventory of each parent/property-shape association.

## 4. OntoLex Core

### 4.1 Lexical entries and forms

`LexicalEntryShape` requires at least one value along the union of `lexicalForm`, `canonicalForm` and `otherForm`. Every value must be an `ontolex:Form` and an IRI or blank node. The separate canonical-form shape enforces maximum cardinality one and repeats class and node-kind checks. This redundancy can yield multiple results for a single invalid canonical form. No canonical form is required: lexical traditions without a uniquely privileged lemma remain admissible. No requirement to choose Word, MultiwordExpression or Affix is imposed.

`FormShape` requires at least one `writtenRep`, with datatype `rdf:langString`. Optional `phoneticRep` and generic `representation` values must also be language-tagged strings. Multiple written or phonetic representations are allowed. The explicit written-form requirement means a purely phonetic representation does not suffice, even if useful in particular resources. This is a profile choice that merits testing against oral-language resources. No orthographic equivalence, script validity or language-tag consistency is checked.

`morphologicalPattern` must point to a resource; multiple patterns trigger a warning. More than one LexInfo 3.0 `partOfSpeech` value also triggers a warning, with no minimum and no controlled-vocabulary membership check. `CanonicalFormLabelShape` targets every subject of `canonicalForm` and recommends at least one `rdfs:label`. It does not check the label's datatype, language or agreement with the canonical written representation.

### 4.2 Denotation

On lexical entries, `denotes` must point to an IRI or blank node. `IsDenotedByShape` checks that the values of `isDenotedBy` are lexical entries and resources. No requirement is made to denote anything, to assert both directions, or to identify the ontological category of the denoted resource. No property-chain inference is assumed.

### 4.3 Senses and references

For each lexical sense, define E(s) as the union of outgoing `isSenseOf` values and incoming `sense` subjects. The profile requires |E(s)| = 1 and every member to be a lexical entry and resource. Conversely, outgoing `sense` values of targeted entries must be lexical senses and resources.

Define R(s) as outgoing `reference` values union incoming `isReferenceOf` subjects. The profile separates the lower bound (warning if |R(s)| = 0) from the upper bound (violation if |R(s)| > 1) and requires resource-valued references. This accommodates dictionary senses defined by textual glosses without external ontological references. It does not establish that any such gloss exists or is adequate. The inverse-property target permits `isReferenceOf` values belonging to either `LexicalSense` or `synsem:OntoMap`.

```turtle
# Illustrative excerpt, simplified from the implementation
sh:path [ sh:alternativePath (
    ontolex:reference [ sh:inversePath ontolex:isReferenceOf ]
) ] ;
sh:minCount 1 ;
sh:severity sh:Warning .
```

The actual implementation uses a separate property shape for the maximum and node-kind constraints so that a missing reference is not conflated with a malformed reference.

### 4.4 Usage and lexical concepts

`usage` on senses is resource-valued, with no prescribed internal pragmatic model. `evokes` and `isLexicalizedSenseOf` point to lexical concepts; `isEvokedBy` points to entries; `lexicalizedSense` points to senses. These checks combine class and resource constraints. `isConceptOf` is resource-valued. The property-targeted `concept` check requires lexical-concept values. No minimum lexicalisation, obligatory reference, symmetry or inverse materialisation is imposed.

A concept set must have at least one incoming `skos:inScheme` subject satisfying `sh:class ontolex:LexicalConcept`. This is a qualified minimum count, not a requirement that every SKOS member be a lexical concept. The direction is intentionally from member to scheme, evaluated inversely from the set. The design notes identify a discrepancy with the direction of the restriction in the available core ontology; this choice should be documented in any formal ontology comparison. Generic SKOS schemes are not targeted merely because they are schemes.

## 5. Synsem

The module is intentionally lightweight. On entries, `synBehavior` values must be syntactic frames; on frames, `synArg` values must be syntactic arguments. Both checks include resource node kind. The reusable `OntoCorrespondenceShape`, attached to senses and ontology maps, checks the union of `ontoCorrespondence`, `isA`, `subjOfProp` and `objOfProp` for syntactic-argument class and resource node kind.

On ontology maps, `ontoMapping` values must be lexical senses and resources, with a warning for more than one. The alternative reference path has maximum cardinality one and resource node kind but no minimum. `submap` must point to ontology maps and resources. On syntactic arguments, `marker` is resource-valued and `optional` must be `xsd:boolean`; multiple optionality values trigger a warning. On senses, the union of `condition`, `propertyDomain` and `propertyRange` must be resource-valued.

There are no mandatory syntactic frames, arguments, mapping references or markers, no constraints on frame arity, argument uniqueness, recursive mapping cycles, or compatibility between syntactic roles and ontology-property signatures. Formal property directions and subproperty coverage warrant independent review against the Synsem ontology; the implementation and its tests do not establish formal equivalence to that ontology.

## 6. Decomp

Three property checks implement the deliberately minimal decomposition profile:

| Path | Parent target | Requirement |
|---|---|---|
| `decomp:subterm` | LexicalEntry | LexicalEntry class |
| `decomp:constituent` | LexicalEntry and Component | Component class |
| `decomp:correspondsTo` | Component | IRI or blank node |

`ConstituentPropertyShape` is reused by both parent shapes. The resource-only constraint on `correspondsTo` accommodates examples involving syntactic structures as well as lexical entries; the design notes discuss the tension between the formal range and the guideline example. No ordering, completeness, tree structure, acyclicity, mandatory component count or reconstruction of the surface form is required. The class-only checks produce one class failure for a literal, rather than a separate node-kind failure.

## 7. Vartrans

Direct relations are checked on their corresponding core classes: `lexicalRel` and `translatableAs` must point to entries, `senseRel` or `translation` to senses, and `conceptRel` to concepts. The latter two sense properties are checked using a shared alternative path.

For a reified relation r, define T(r) as the union of values of `relates`, `source` and `target`. The generic relation shape requires exactly two distinct endpoints, each satisfying at least one of the classes LexicalEntry, LexicalSense or LexicalConcept (`sh:or`). It explicitly targets the generic class and five specialised classes. Specialised shapes further require homogeneous endpoint classes for lexical, sense (including terminological and translation), and conceptual relations. A generic relation may mix endpoint classes; specialised relations may not, unless endpoints have the requisite multiple types.

`category` must be a resource, but is optional and not restricted to a taxonomy. `trans` on a translation set must point to Translation instances, with no minimum cardinality. All Vartrans constraints have violation severity. The endpoint union does not require exactly one source and one target: two source values or two undirected `relates` values can satisfy it. This is intentional permissiveness in the current implementation, not a proof of directional correctness. No cross-language restriction, symmetry, shared-reference requirement or translation equivalence test is imposed.

## 8. LIME

### 8.1 Lexicon metadata

A lexicon should contain at least one entry (warning); each member must be a lexical entry (violation). Exactly one `lime:language` is required. The reusable language property shape accepts `xsd:language` or `xsd:string` via `sh:or`. It is also attached to lexical entries, concept sets and lexicalization sets. Only entries have an additional maximum-one warning; the latter two sets have no language cardinality constraint. Accepting strings intentionally does not enforce language-code syntax or correspondence with form language tags.

`lexicalEntries` on a lexicon and `concepts` on a concept set must be non-negative `xsd:integer` values. `linguisticCatalog` is resource-valued. No reconciliation with actual membership counts is performed.

### 8.2 Dataset descriptions

`LexicalizationSetShape` checks resource-valued `referenceDataset` and `lexicalizationModel`, a `lexiconDataset` belonging to `lime:Lexicon`, and optional language metadata. `LexicalLinksetShape` checks resource-valued `referenceDataset` and a `conceptualDataset` belonging to `ontolex:ConceptSet`. `ConceptualizationSetShape` checks the lexicon and conceptual dataset classes. Lexicalization sets and lexical linksets share checks on `partition` (lexicalization set or lexical linkset) and resource-valued `resourceType`. These constraints do not require any of these properties to exist.

### 8.3 Statistics

A common node shape targets all three dataset-set classes. Its count path is the union of `lexicalEntries`, `references`, `lexicalizations`, `concepts`, `links` and `conceptualizations`; values must have datatype `xsd:integer` and be >= 0. Its decimal path is the union of `avgNumOfLexicalizations`, `avgNumOfLinks`, `percentage`, `avgAmbiguity` and `avgSynonymy`; values must have datatype `xsd:decimal` and be >= 0. Exact datatype constraints do not accept every numerically equivalent XSD type: for example, integer 1 is not an `xsd:decimal` literal. No percentage upper bound or consistency equation is enforced. The broad targeting does not establish which statistical properties are appropriate for which class. Union paths may obscure the originating predicate and collapse identical values used on multiple predicates.

## 9. Testing architecture

### 9.1 Structural checks

`tests/test_shapes.py` checks existence, successful Turtle parsing with a nonempty graph, and Meta-SHACL validation using an empty data graph. The three tests were reported passing. Meta-SHACL establishes structural validity of the shapes, not correctness of their linguistic interpretation.

### 9.2 Behavioural tests

Each module test file uses RDFLib to construct a small graph from prefixes, a valid shared fixture (where applicable) and case-specific triples. pytest parametrisation supplies a case identifier and expected counts of violations and warnings. The shapes graph is loaded through a module-scoped fixture. pySHACL runs without inference; the report is queried for `sh:resultSeverity`. The tests assert exact counts and the corresponding Boolean conformance status. A negative test passes when the anticipated validation failures occur.

```python
conforms, report, report_text = validate(
    data_graph=data, shacl_graph=shapes_graph,
    inference="none", allow_warnings=False
)
violations = sum(1 for _ in report.subjects(SH.resultSeverity, SH.Violation))
warnings = sum(1 for _ in report.subjects(SH.resultSeverity, SH.Warning))
assert violations == expected_violations, report_text
assert warnings == expected_warnings, report_text
assert conforms == (expected_violations == 0 and expected_warnings == 0)
```

The following counts are reconstructed from the authored test batches, not independently collected from the current repository:

| Test file | Planned cases | Main coverage |
|---|---:|---|
| test_shapes.py | 3 | Existence, syntax, Meta-SHACL |
| test_ontolex_entries.py | 14 | Form alternatives, cardinality, POS |
| test_ontolex_forms.py | 20 | Representations, patterns, labels |
| test_ontolex_semantics.py | 15 | Denotation and inverse relation |
| test_ontolex_senses.py | 25 | Entry association, reference, inverse paths |
| test_ontolex_usage.py | 9 | Optional resource-valued usage |
| test_ontolex_concepts.py | 35 | Concept links and qualified membership |
| test_synsem.py | 54 | Frames, arguments, maps, conditions |
| test_decomp.py | 25 | Subterms, constituents, correspondences |
| test_vartrans.py | 51 | Direct and reified relations, translation |
| test_lime.py | 291 | Metadata, dataset relations, statistics |
| Total | 542 | Expected collection size |

The user reported that all tests passed after the LIME expectation correction. The exact final pytest collection count and CI run were not supplied. The tests include positive cases for intentionally permitted alternatives, not only malformed data. Examples include inverse-only sense association, entries without canonical forms, unlexicalised concepts and empty translation sets.

### 9.3 LIME debugging episode

The initial LIME run yielded 238 passing and 53 failing tests. All reported failures concerned expected result multiplicity: nonnumeric strings or IRIs violated both the datatype and the minimum-inclusive constraint, whereas the tests expected only one violation. The affected cases comprised two explicit metadata cases and 17 generated cases for each of three dataset-set classes. The generated matrix contains six count properties and five decimal properties, each tested with six value patterns on three classes (198 cases). The correction changed expected counts from one to two for nonnumeric string and relevant IRI cases; it did not relax the shapes. The subsequent run was reported passing. This episode demonstrates why result counts cannot be interpreted as counts of independent erroneous RDF statements.

### 9.4 Limits of the assertions

Count-only assertions can pass for the wrong reason if an expected failure disappears and an unrelated failure replaces it. Stronger tests should assert tuples of source shape, constraint component, focus node, value and path, with stable identification of anonymous shapes. Shared fixtures and repeated validation helpers could be refactored into common infrastructure. No formal constraint-coverage percentage has been established.

## 10. Repository and execution environment

The repository is organised into `shapes/`, `docs/`, `tests/`, `legacy/`, `scripts/`, `datasets/` and local `reports/`. The principal shapes file is `shapes/ontolex-shapes.ttl`; the rationale is `docs/SHACL4OntoLex.md`. The README contains installation, execution and contributor instructions. Python 3.12 is the recommended environment; dependencies are RDFLib, pySHACL and pytest. The initial requirements are unpinned, which is convenient but limits exact reproducibility.

```bash
python -m venv .venv
# Activate using the command appropriate to the operating system.
python -m pip install -r requirements.txt
python -m pytest -v
python -m pytest tests/test_lime.py -q
```

On Windows PowerShell, activation is `.\\.venv\\Scripts\\Activate.ps1` (use ordinary single backslashes in the actual command); on POSIX shells use `source .venv/bin/activate`. A GitHub Actions workflow was prepared to install dependencies and run pytest on pushes, pull requests and manual dispatch. Its successful execution has not been independently confirmed. Local datasets and generated reports are intended to be ignored by Git, with the demonstration dataset excepted. Published experimental summaries should be explicitly curated rather than committing all raw outputs.

## 11. Dataset validation pipeline

### 11.1 Interface

The script `scripts/validate_dataset.py` provides a reusable command-line interface:

```bash
python scripts/validate_dataset.py datasets/example.ttl
python scripts/validate_dataset.py datasets/my-lexicon.rdf --format xml
python scripts/validate_dataset.py datasets/example.ttl --inference rdfs
python scripts/validate_dataset.py datasets/example.ttl --shapes comparison/mccrae-shapes.ttl
```

The second and fourth commands use illustrative paths; those files must exist. Options include `--format`, `--shapes`, `--output` and `--inference` (none, rdfs, owlrl, both). The default is no inference. Input is a local RDF graph; there is no remote endpoint retrieval or explicit named-graph selection. The script checks input file existence before parsing.

### 11.2 Processing

The implementation loads the dataset with RDFLib, parses the shapes as Turtle, canonicalises the shapes graph with `rdflib.compare.to_canonical_graph`, and copies triples and namespace bindings into a new graph. It invokes pySHACL with full reporting (`abort_on_first=False`), strict warning/info handling and the selected inference mode. It serialises the RDF report, saves the textual report, extracts result records and aggregates counts. Canonicalisation is intended to make anonymous shape identifiers reproducible for unchanged graphs; it does not guarantee persistence across shape edits or library versions. The CHAMUçA and demonstration reports exhibited matching identifiers for the reference-warning shape.

### 11.3 Outputs

Default output is `reports/<dataset-stem>/<UTC-run-id>/`, with microsecond-resolution timestamps. The optional explicit output directory can overwrite existing files.

| File | Contents |
|---|---|
| validation-report.ttl | Complete RDF validation report |
| validation-report.txt | Human-readable pySHACL report |
| results.csv | Result ID, severity, focus node, value, path, source shape, constraint component, message |
| summary.csv | Grouping by severity, source shape, component and path; result count and distinct focus-node count |
| metadata.json | Input paths and SHA-256 hashes, UTC date, inference and severity options, conformance, graph size, explicit type counts, result counts, distinct focus nodes, loading and validation times, library versions |

CSV output uses UTF-8 with BOM for spreadsheet compatibility. The RDF report remains the authoritative structured result; CSV is a convenient projection. Counts of explicit type assertions exclude subclass-only instances. The reported validation duration excludes parsing, shape canonicalisation and report generation. The script currently counts all typed validation results, not only top-level `sh:result` links; nested details could affect comparisons with other validators. Complex paths and anonymous shapes appear as blank-node IDs in CSV. Grouping by such IDs may fragment equivalent paths, and distinct-node counts cannot generally be summed across groups. The script does not use a nonzero process exit status for ordinary nonconformance, so it should not be used as a CI gate without adaptation.

### 11.4 Reproducibility

SHA-256 hashes identify exact input bytes, not semantic graph equivalence. Package versions and inference configuration help reproduce results. Additional research metadata must record dataset source URL, licence, release or retrieval date, language, preprocessing, ontology imports, named-graph selection and repository commit. Preserve original inputs and reports under appropriate access controls. Pin dependencies or archive a lockfile for publication-grade replication. Do not equate absence of violations with complete target coverage.

## 12. Experimental results

### 12.1 Controlled demonstration

The bundled example contains two entries, two forms and one sense. The cat form deliberately lacks a language tag; its sense lacks a reference. The dog entry is valid. The supplied summary showed one `DatatypeConstraintComponent` violation on `ontolex:writtenRep` and one `MinCountConstraintComponent` warning on the alternative reference path, each affecting one focus node. This confirms the basic pipeline and expected severity separation for this fixture. It does not test every reporting feature.

### 12.2 CHAMUçA baseline

The first real-resource run used a CHAMUçA Turtle file. The exact filename, language, graph size, input hashes and class counts were not supplied in the reported output and must not be inferred. The run used the baseline configuration as instructed; its metadata file should be retained to verify this.

| Metric | Reported value |
|---|---:|
| Conforms | False |
| Violations | 0 |
| Warnings | 233 |
| Information results | 0 |
| Distinct affected resources | 233 |
| Validation time | 0.216 s |

| Warning category | Component | Results | Distinct focus nodes | Share of warnings |
|---|---|---:|---:|---:|
| Missing lexical sense reference | MinCountConstraintComponent | 127 | 127 | 54.5% |
| Missing label on canonical-form subject | MinCountConstraintComponent | 106 | 106 | 45.5% |

The reference-warning shape identifier matches the controlled demonstration (`_:cb2fab774811fdf104d83389f7757a198b04ea3f2cbdabe077f7f828a386ee8e094`). The second shape (`_:cb26aa2c513faab5f19c992249d0af488489dec1d50170b874f7fc6e2f4fd836648`) reports `rdfs:label`. The latter targets subjects of canonicalForm, not necessarily only explicitly typed entries. The counts indicate missing recommended information, not malformed existing values. The reported global distinct count equals the sum of the two group counts, indicating no overlap between the reported focus-node sets in this run.

The missing references are consistent with traditional lexicographic senses that do not link to an external ontology, but individual glosses and modelling choices have not been inspected. Missing labels may be recoverable from canonical forms; automatic generation should respect multilingual and multiple-representation cases. No artificial ontological references should be added merely to eliminate warnings. Preserve the baseline before any data or shape changes.

The zero violations finding applies only to targeted nodes and applicable constraints. It does not establish that all lexical resources were targeted, that the data are complete, or that the profile has no false negatives. The percentages above use warning count as denominator, not total senses or entries. To estimate warning incidence, obtain actual target populations (including subclass membership) and distinguish canonical-form subjects from all entries. One timing observation on an unspecified graph is not a scalability benchmark. CHAMUçA is an internally developed resource, so independent datasets are necessary for external validity.

## 13. Comparison with alternative shapes

An alternative OntoLex validator shapes file was supplied by John McCrae. Appendix A of the design notes records preliminary observations, including possible targeting-direction issues for `isLexicalizedSenseOf`, language-tag constraints on numeric LIME values, treatment of `referenceDataset`, restrictive language-code patterns, and differences in blank-node handling, reference severity, canonical forms and external vocabulary use. These are hypotheses from the earlier review, not independently reproduced defects in this report. No changes were made to our profile solely to align with the alternative.

A controlled comparison should use identical input bytes, explicit engine versions, documented inference and severity policies, and comparable target populations. Record each validator's findings separately, then map semantically equivalent constraints. Differences in result totals alone are not meaningful because constraints can overlap, severity policies differ, and one implementation may emit multiple results for a single problematic value. Manually classify representative disagreements against the guidelines and actual lexicographic requirements.

## 14. Coverage audit

The audit was planned but deferred in favour of real-resource validation. A proposed inventory script canonicalises the shapes graph, extracts constraint declarations and records shape ID, path, component, value, severity, parents and targets. Its execution was not confirmed. The machine-extracted appendix below is a static inventory, not a completed coverage audit.

A robust audit should separate executable property-shape/component pairs from nested logical branch shapes and qualified-value shapes. The latter may be evaluated internally without independent top-level validation results. Structural `sh:property` links should not be counted as independent failure requirements. Capture report evidence from passing tests, map `sh:sourceShape` and `sh:sourceConstraintComponent` to canonical inventory IDs, and verify that canonical identifiers survive pySHACL processing. Record test identifiers and focus/value/path evidence. Shared shapes require coverage by parent context as well as by component. Negative coverage measures observed failures; positive coverage requires evidence that a relevant target and value actually exercised the constraint. Empty target sets and optional absent properties can produce vacuous success. Alternative-path branches, inverse directions, logical branches, severity and cross-module interactions need separate checks. Report numerator, denominator and exclusions explicitly; do not infer 100% coverage from passing tests.

## 15. Technical limitations and research roadmap

| Priority | Task | Acceptance criterion |
|---|---|---|
| High | Verify target populations | Report targeted and untargeted resources by class/property and inference configuration |
| High | Improve report paths | Render inverse/alternative/sequence paths and parent shape names; retain raw RDF identifiers |
| High | Independent empirical evaluation | Document diverse resources, provenance, baseline runs and manually adjudicated findings |
| High | Constraint coverage audit | Explicit inventory, negative evidence, positive scenarios and justified exclusions |
| Medium | Strengthen assertions | Check expected components and focus nodes, not only severity totals |
| Medium | Ontology cross-check | Review all module axioms and prose, distinguishing deliberate deviations from errors |
| Medium | Reproducibility | Pin dependencies, record commit and Python version, preserve input hashes and experiment manifests |
| Medium | Compare validators | Matched experiments and qualitative disagreement analysis |
| Medium | Reporting efficiency | Aggregate counts and focus-node sets in one pass rather than rescanning all results for each group |
| Later | Named graphs and endpoints | Explicit dataset/graph selection and documented preprocessing |

Further technical risks include duplicated class/node-kind failures, overly broad statistical unions, exact datatype choices, limited property-subject targeting, absence of language consistency checks, and possible canonicalisation cost for larger shapes graphs. The validator loads data and reports in memory; performance and memory usage should be measured over increasing dataset sizes. External ontologies, language-specific categories and newer OntoLex modules are outside the current systematic scope. The LexInfo POS warning is a limited exception, not a full linguistic-description profile.

The initial implementation, controlled tests and demonstration pipeline are complete for the present development phase. Empirical evaluation, comprehensive coverage measurement and formal cross-checking remain research tasks. The shapes should be revised on documented linguistic and technical grounds, not simply to minimise reported warnings or violations.

## 16. References

- W3C Ontology-Lexica Community Group. 2016. [Lexicon Model for Ontologies: Community Report](https://www.w3.org/2016/05/ontolex/).
- W3C. 2017. [Shapes Constraint Language (SHACL)](https://www.w3.org/TR/shacl/).
- W3C. [OWL 2 Web Ontology Language Primer](https://www.w3.org/TR/owl2-primer/).
- W3C. [RDF 1.1 Concepts and Abstract Syntax](https://www.w3.org/TR/rdf11-concepts/).
- W3C. [SKOS Simple Knowledge Organization System Reference](https://www.w3.org/TR/skos-reference/).
- [Shape Expressions (ShEx)](https://shex.io/) — alternative RDF validation language, not implemented in this project.
- [RDFLib documentation](https://rdflib.readthedocs.io/); [pySHACL](https://github.com/RDFLib/pySHACL); [pytest](https://docs.pytest.org/).

## 17. Machine-extracted shape inventory

The following table is generated from the local consolidated Turtle snapshot. Each row represents a parent node shape and its referenced property shape. Shared property shapes appear under each parent. Logical branch requirements and qualified-value constraints are rendered inline. This inventory is not a test coverage measurement.

Snapshot SHA-256: `56624ea4bcf7a03482aee672f77d013aba0c7b01e7d0093809c1460497a10a3f`

| Parent shape | Path | Constraints | Severity | Property shape |
|---|---|---|---|---|
| `CanonicalFormLabelShape` | `rdfs:label` | `minCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `ComponentShape` | `decomp:constituent` | `class decomp:Component` | `sh:Violation` | `ConstituentPropertyShape` |
| `ComponentShape` | `decomp:correspondsTo` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `ConceptPropertyShape` | `ontolex:concept` | `class ontolex:LexicalConcept; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `ConceptSetShape` | `^skos:inScheme` | `qualifiedMinCount "1"^^xsd:integer; qualified value [class ontolex:LexicalConcept]` | `sh:Violation` | `anonymous` |
| `ConceptSetShape` | `lime:concepts` | `datatype xsd:integer; minInclusive "0"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `ConceptSetShape` | `lime:language` | `OR [datatype xsd:language; datatype xsd:string]` | `sh:Violation` | `LanguagePropertyShape` |
| `ConceptualRelationShape` | `(vartrans:relates OR vartrans:source OR vartrans:target)` | `class ontolex:LexicalConcept` | `sh:Violation` | `anonymous` |
| `ConceptualizationSetShape` | `lime:conceptualDataset` | `class ontolex:ConceptSet` | `sh:Violation` | `ConceptualDatasetShape` |
| `ConceptualizationSetShape` | `lime:lexiconDataset` | `class lime:Lexicon` | `sh:Violation` | `LexiconDatasetShape` |
| `FormShape` | `ontolex:phoneticRep` | `datatype rdf:langString` | `sh:Violation` | `anonymous` |
| `FormShape` | `ontolex:representation` | `datatype rdf:langString` | `sh:Violation` | `anonymous` |
| `FormShape` | `ontolex:writtenRep` | `datatype rdf:langString; minCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `IsDenotedByShape` | `ontolex:isDenotedBy` | `class ontolex:LexicalEntry; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `IsReferenceOfShape` | `ontolex:isReferenceOf` | `nodeKind sh:BlankNodeOrIRI; OR [class ontolex:LexicalSense; class synsem:OntoMap]` | `sh:Violation` | `anonymous` |
| `LexicalConceptShape` | `ontolex:isConceptOf` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalConceptShape` | `ontolex:isEvokedBy` | `class ontolex:LexicalEntry; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalConceptShape` | `ontolex:lexicalizedSense` | `class ontolex:LexicalSense; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalConceptShape` | `vartrans:conceptRel` | `class ontolex:LexicalConcept` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `(ontolex:lexicalForm OR ontolex:canonicalForm OR ontolex:otherForm)` | `class ontolex:Form; nodeKind sh:BlankNodeOrIRI; minCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `decomp:constituent` | `class decomp:Component` | `sh:Violation` | `ConstituentPropertyShape` |
| `LexicalEntryShape` | `decomp:subterm` | `class ontolex:LexicalEntry` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `lexinfo:partOfSpeech` | `maxCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `LexicalEntryShape` | `lime:language` | `OR [datatype xsd:language; datatype xsd:string]` | `sh:Violation` | `LanguagePropertyShape` |
| `LexicalEntryShape` | `lime:language` | `maxCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `LexicalEntryShape` | `ontolex:canonicalForm` | `class ontolex:Form; nodeKind sh:BlankNodeOrIRI; maxCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `ontolex:denotes` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `ontolex:evokes` | `class ontolex:LexicalConcept; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `ontolex:morphologicalPattern` | `maxCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `LexicalEntryShape` | `ontolex:morphologicalPattern` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `ontolex:sense` | `class ontolex:LexicalSense; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `synsem:synBehavior` | `class synsem:SyntacticFrame; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `vartrans:lexicalRel` | `class ontolex:LexicalEntry` | `sh:Violation` | `anonymous` |
| `LexicalEntryShape` | `vartrans:translatableAs` | `class ontolex:LexicalEntry` | `sh:Violation` | `anonymous` |
| `LexicalLinksetShape` | `lime:conceptualDataset` | `class ontolex:ConceptSet` | `sh:Violation` | `ConceptualDatasetShape` |
| `LexicalLinksetShape` | `lime:partition` | `OR [class lime:LexicalizationSet; class lime:LexicalLinkset]` | `sh:Violation` | `PartitionPropertyShape` |
| `LexicalLinksetShape` | `lime:referenceDataset` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `ReferenceDatasetShape` |
| `LexicalLinksetShape` | `lime:resourceType` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `ResourceTypePropertyShape` |
| `LexicalRelationShape` | `(vartrans:relates OR vartrans:source OR vartrans:target)` | `class ontolex:LexicalEntry` | `sh:Violation` | `anonymous` |
| `LexicalSenseShape` | `(ontolex:isSenseOf OR ^ontolex:sense)` | `class ontolex:LexicalEntry; nodeKind sh:BlankNodeOrIRI; minCount "1"^^xsd:integer; maxCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexicalSenseShape` | `(ontolex:reference OR ^ontolex:isReferenceOf)` | `minCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `LexicalSenseShape` | `(ontolex:reference OR ^ontolex:isReferenceOf)` | `nodeKind sh:BlankNodeOrIRI; maxCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexicalSenseShape` | `(synsem:condition OR synsem:propertyDomain OR synsem:propertyRange)` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalSenseShape` | `(synsem:ontoCorrespondence OR synsem:isA OR synsem:subjOfProp OR synsem:objOfProp)` | `class synsem:SyntacticArgument; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `OntoCorrespondenceShape` |
| `LexicalSenseShape` | `(vartrans:senseRel OR vartrans:translation)` | `class ontolex:LexicalSense` | `sh:Violation` | `anonymous` |
| `LexicalSenseShape` | `ontolex:isLexicalizedSenseOf` | `class ontolex:LexicalConcept; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalSenseShape` | `ontolex:usage` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalStatisticsShape` | `(lime:avgNumOfLexicalizations OR lime:avgNumOfLinks OR lime:percentage OR lime:avgAmbiguity OR lime:avgSynonymy)` | `datatype xsd:decimal; minInclusive "0"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexicalStatisticsShape` | `(lime:lexicalEntries OR lime:references OR lime:lexicalizations OR lime:concepts OR lime:links OR lime:conceptualizations)` | `datatype xsd:integer; minInclusive "0"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexicalizationSetShape` | `lime:language` | `OR [datatype xsd:language; datatype xsd:string]` | `sh:Violation` | `LanguagePropertyShape` |
| `LexicalizationSetShape` | `lime:lexicalizationModel` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexicalizationSetShape` | `lime:lexiconDataset` | `class lime:Lexicon` | `sh:Violation` | `LexiconDatasetShape` |
| `LexicalizationSetShape` | `lime:partition` | `OR [class lime:LexicalizationSet; class lime:LexicalLinkset]` | `sh:Violation` | `PartitionPropertyShape` |
| `LexicalizationSetShape` | `lime:referenceDataset` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `ReferenceDatasetShape` |
| `LexicalizationSetShape` | `lime:resourceType` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `ResourceTypePropertyShape` |
| `LexicoSemanticRelationShape` | `(vartrans:relates OR vartrans:source OR vartrans:target)` | `minCount "2"^^xsd:integer; maxCount "2"^^xsd:integer; OR [class ontolex:LexicalEntry; class ontolex:LexicalSense; class ontolex:LexicalConcept]` | `sh:Violation` | `anonymous` |
| `LexicoSemanticRelationShape` | `vartrans:category` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `LexiconShape` | `lime:entry` | `class ontolex:LexicalEntry` | `sh:Violation` | `anonymous` |
| `LexiconShape` | `lime:entry` | `minCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `LexiconShape` | `lime:language` | `OR [datatype xsd:language; datatype xsd:string]` | `sh:Violation` | `LanguagePropertyShape` |
| `LexiconShape` | `lime:language` | `minCount "1"^^xsd:integer; maxCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `LexiconShape` | `lime:lexicalEntries` | `datatype xsd:integer; minInclusive "0"^^xsd:integer` | `sh:Violation` | `LexicalEntriesCountShape` |
| `LexiconShape` | `lime:linguisticCatalog` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `OntoMapShape` | `(ontolex:reference OR ^ontolex:isReferenceOf)` | `nodeKind sh:BlankNodeOrIRI; maxCount "1"^^xsd:integer` | `sh:Violation` | `anonymous` |
| `OntoMapShape` | `(synsem:ontoCorrespondence OR synsem:isA OR synsem:subjOfProp OR synsem:objOfProp)` | `class synsem:SyntacticArgument; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `OntoCorrespondenceShape` |
| `OntoMapShape` | `synsem:ontoMapping` | `class ontolex:LexicalSense; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `OntoMapShape` | `synsem:ontoMapping` | `maxCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `OntoMapShape` | `synsem:submap` | `class synsem:OntoMap; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `SenseRelationShape` | `(vartrans:relates OR vartrans:source OR vartrans:target)` | `class ontolex:LexicalSense` | `sh:Violation` | `anonymous` |
| `SyntacticArgumentShape` | `synsem:marker` | `nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `SyntacticArgumentShape` | `synsem:optional` | `datatype xsd:boolean` | `sh:Violation` | `anonymous` |
| `SyntacticArgumentShape` | `synsem:optional` | `maxCount "1"^^xsd:integer` | `sh:Warning` | `anonymous` |
| `SyntacticFrameShape` | `synsem:synArg` | `class synsem:SyntacticArgument; nodeKind sh:BlankNodeOrIRI` | `sh:Violation` | `anonymous` |
| `TranslationSetShape` | `vartrans:trans` | `class vartrans:Translation` | `sh:Violation` | `anonymous` |
