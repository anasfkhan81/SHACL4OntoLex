# Comparative technical report: SHACL4OntoLex and John's OntoLex validator

*Working document for discussion with the coauthors — 1 December 2026*

## 1. Scope and evidence

This report compares the supplied `ontolex-shapes-v1.ttl` (our profile, hereafter A) and `ontolex-shapes (1).ttl` (John's profile, hereafter B). Both files were reopened and parsed with RDFLib. The comparison is of these snapshots, not necessarily the latest GitHub versions. B explicitly describes itself as a SHACL translation of `src/ontolex-validator.py`, retaining diagnostic codes and documenting deviations from that program. A was developed by examining the OntoLex Community Report and deciding which conditions are appropriate for heterogeneous lexical resources. Neither approach should be judged solely by the number of shapes.

This is a static comparison, not a comparative benchmark. pySHACL is not installed in the current analysis environment; the examples below are predicted outcomes, not newly executed tests. The original Python validator and the full module ontologies have not been independently checked in this comparison. No changes have been made to either profile.

## 2. Architectural comparison

| Measure (machine-counted from RDF graphs) | A | B |
|---|---:|---:|
| RDF triples | 586 | 214 |
| Explicit `sh:NodeShape` instances | 23 | 13 |
| Distinct objects of `sh:property` | 64 | 14 |
| Distinct objects of `sh:sparql` | 0 | 10 |
| Distinct objects of `sh:target` | 0 | 9 |

These counts are not counts of independent rules: a SPARQL query can check many predicates, a property shape can express several constraints, and reusable shapes can have multiple parents.

A uses SHACL Core, primarily class targets, with selected property-subject targets and reusable property shapes. It checks paths, cardinalities, datatypes, resource kinds and classes. Alternative and inverse paths reduce dependence on materialized subproperty and inverse-property entailments. B combines Core property shapes, SHACL-SPARQL constraints and SPARQL targets (SHACL Advanced Features). Its design reproduces the behaviour of an existing validator, including heuristic identification of resources and triple-level diagnostics. Running B in pySHACL requires enabling advanced features for its custom targets; running both with identical default settings would not be a fair comparison.

A is not simply stricter or more permissive than B. It is stricter about structural integrity and explicit typing of values, but more permissive about completeness, external vocabularies and certain editorial practices. B is broader in detecting suspicious triples irrespective of explicit typing.

### 2.1 Target selection

B's five principal resource shapes select explicitly typed entries, senses, forms, components and lexicons through SPARQL, together with candidates identified by unambiguous domain properties or range properties. Range candidates must also occur as subjects of a triple in one of the five module namespaces. This gate intentionally reproduces the Python validator's behaviour. A generally selects instances through `sh:targetClass`; SHACL class targeting can also use subclass relationships present in the data graph. It does not generally infer a subject's type from property use.

Consequences:

- An untyped subject using `ontolex:writtenRep` is checked as a form by B, but not normally by A.
- An untyped object of a typed entry's `canonicalForm` fails A's class constraint even if it has a written representation; B can inspect its representation without requiring an explicit Form type.
- An object-only untyped form can escape B's form checks because of its deliberate gate; A can detect the missing class on the linking entry.
- A typed subclass instance may be selected by A through a subclass hierarchy present in the graph, while B's exact `?this a <Class>` branch alone does not select it. B may nevertheless select it through property use.

These are different policies about incomplete RDF, not automatically defects. A future optional diagnostic layer could identify untyped candidates without silently treating them as fully typed resources. Adding property targets indiscriminately would risk false positives for properties with multiple domains.

## 3. OntoLex Core

### 3.1 Lexical entries and forms

| Requirement | A | B |
|---|---|---|
| At least one form through lexicalForm/canonicalForm/otherForm | Violation | No equivalent minimum; missing canonical form warning |
| At most one canonical form | Violation | Violation |
| Canonical form required | No | Warning |
| Form values typed as Form | Violation on targeted entry | No equivalent class constraint |
| Written representation required | Violation | Violation |
| Written/phonetic/general representation language-tagged | rdf:langString | Literal and language-tag checks plus regex |
| Morphological pattern | Resource; maximum one warning | Generic object-kind check |
| Part of speech | Maximum one warning, LexInfo 3.0 | No equivalent cardinality rule |
| Entry label | Warning on subjects of canonicalForm | Info on all selected entries |
| Entry language | Optional; maximum one warning; datatype | Missing Info; multiple Violation; global language checks |

The absence of a canonical form is a modelling choice: A permits a repertoire of forms without selecting a privileged lemma. B makes this situation visible but does not classify it as a major error. Conversely A rejects an entry with no forms, even though B has only a missing-canonical-form warning (plus possible unrelated diagnostics). We recommend retaining A's minimum over the alternative path and discussing whether the canonical-form warning belongs in an optional dictionary-oriented profile.

A's label check is conditional on use of canonicalForm, and B's is broader but less severe. Neither checks that the label agrees with the canonical written representation. A's conditional shape targets subjects of canonicalForm regardless of explicit type; this is a deliberate exception to its usual class targeting.

### 3.2 Senses and references

A requires exactly one associated lexical entry through `isSenseOf` or the inverse of `sense`, including a class and resource-kind check. B has no corresponding association constraint. Both check reference cardinality, but A uses the union of `reference` and inverse `isReferenceOf`; B uses the forward property only.

| Situation | A | B |
|---|---|---|
| Missing reference | Warning | Violation (`SENSE_NO_REF`) |
| Multiple distinct references | Violation | Warning (`SENSE_MANY_REF`) |
| Reference expressed only inversely | Accepted for reference existence | Missing-reference violation on selected sense |
| Sense without associated entry | Violation | No dedicated rule |

A's lower severity for missing references accommodates historical and traditional dictionaries whose senses are described through glosses and definitions rather than ontology entities. B's stricter minimum better reflects an ontology-lexicalization use case. A's stricter maximum reflects the structural expectation of a single referent. These choices should be discussed explicitly rather than treated as bugs.

A additionally checks `sense`, `isDenotedBy`, `isReferenceOf`, `denotes` and `usage` ranges or resource kinds. In particular, `isReferenceOf` accepts either a LexicalSense or a Synsem OntoMap. B checks many of these properties globally for literal objects, but does not provide equivalent class-specific range validation.

### 3.3 Lexical concepts

A checks the ranges of `evokes`, `isEvokedBy`, `lexicalizedSense`, `isLexicalizedSenseOf`, `concept` and the resource kind of `isConceptOf`. It also requires a ConceptSet to have at least one LexicalConcept linked through inverse `skos:inScheme`, using qualified cardinality. B has no dedicated concept or concept-set shape; its generic object-kind and vocabulary checks still apply.

**Likely targeting error in B:** the LexicalSenseShape SPARQL target contains `?s2 ontolex:isLexicalizedSenseOf ?this`. This selects the object, normally a LexicalConcept, as a candidate sense if the additional gate is satisfied. The subject is the sense. A's corresponding range constraint correctly expects a concept. This could produce an inappropriate missing-reference error on a concept. A targeted regression fixture should establish the effect before a patch is proposed.

## 4. Synsem

A checks the ranges of `synBehavior`, `synArg`, the alternative correspondence path (`ontoCorrespondence`, `isA`, `subjOfProp`, `objOfProp`), `ontoMapping` and `submap`, and resource kinds for markers, semantic conditions and mapping references. It checks mapping reference maximum cardinality and warns about multiple ontoMapping values or optional flags. B's dedicated Synsem check is BooleanOptionalShape, supplemented by generic triple checks and target heuristics.

A requires xsd:boolean for optional values on targeted SyntacticArguments; B warns about datatype and separately rejects lexical strings outside true/false/1/0 after lowercasing. B's lexical test therefore accepts uppercase variants as strings, although these are not valid xsd:boolean lexical forms. A's datatype test and B's two-stage diagnosis serve different purposes. B also checks optional on untyped subjects. An agreed test matrix should include typed booleans, untyped strings, uppercase strings, invalid lexical forms, IRIs and conflicting flags. RDF parser normalization may affect these tests.

A does not require every syntactic frame to have arguments or every mapping to be complete. Its Synsem constraints should still be reviewed against the module ontology and examples before claiming exhaustive formal coverage.

## 5. Decomp

A requires subterms to be lexical entries and constituents to be components, including nested constituents. It checks that correspondsTo points to an RDF resource but imposes no cardinality. B's ComponentShape warns when correspondsTo is absent and reports a violation when more than one value occurs. Its global object-kind check also rejects literal values.

B documents historical fixes to the original Python validator's component dispatch and property namespace. Those are useful provenance notes, not independently verified here. A deliberately permits partial decomposition and avoids a narrow correspondsTo class restriction. The question for discussion is whether a component without a corresponding resource is sufficiently useful, and whether multiple corresponding resources should be disallowed in a generic profile. Neither profile comprehensively checks ordering, cycles or consistency with written forms.

## 6. Vartrans

A has dedicated checks for direct lexical, sense, conceptual and translation relations and for reified LexicoSemanticRelation resources. The latter must have exactly two distinct reachable values across relates/source/target, each belonging to an allowed class. Specialized relation shapes restrict endpoint classes; TranslationSet members must be Translations. B has no dedicated reified-relation or translation-set shape, although its generic object-kind and vocabulary checks cover Vartrans predicates.

A's approach has limitations: it does not ensure exactly one source and one target, permits mixed endpoint classes for a generic relation, and rejects self-relations because a path returns distinct RDF nodes. These are consequences of its chosen representation-neutral cardinality rule. Whether self-relations are legitimate, or directional roles should be mandatory for specific relation types, merits discussion. B's generic checks do not resolve these questions.

## 7. LIME

| Requirement | A | B |
|---|---|---|
| Empty lexicon | Warning | Violation |
| Lexicon language exactly one | Violation | Violation |
| Language value datatype | xsd:string or xsd:language on selected classes | Global literal-kind and regex checks |
| Lexicon member class | LexicalEntry | No equivalent range-class rule |
| Counts | Non-negative xsd:integer | Language-tagged text checks |
| Decimal statistics | Non-negative xsd:decimal | Language-tagged text checks |
| referenceDataset | Resource | Classified as datatype property |
| Metadata set structures | Dedicated class/range checks | No dedicated set shapes |

### 7.1 High-priority technical discrepancy: statistics

B's LemonTextPropertyShape includes lime:lexicalEntries, concepts, references, lexicalizations, links, conceptualizations, avgSynonymy, avgAmbiguity, avgNumOfLinks, avgNumOfLexicalizations and percentage. Its NO_LANG query rejects literals with no language tag. A normal integer or decimal literal therefore triggers this diagnostic. Conversely a language-tagged textual number can pass the relevant text checks. This is inconsistent with numerical metadata and should be corrected independently of broader policy choices.

A explicitly checks non-negative integers and decimals. It does not verify that declared counts match actual graph contents, that averages are mathematically consistent, or that percentages satisfy a particular upper bound. Exact datatype requirements may also be stricter than necessary for compatible numeric datatypes; this deserves a separate ontology review.

### 7.2 High-priority technical discrepancy: referenceDataset

B lists lime:referenceDataset among data properties in both its text and object-kind checks. A resource-valued referenceDataset therefore triggers DP_INVALID_OBJ. A treats it as a resource on the relevant metadata classes. The correction in B would require coordinated changes to the text-property list, the data-property list and the exclusion list in the generic object-property query, not merely one edit.

### 7.3 Language codes

B's regex starts with `(...?)`, allowing two or three arbitrary characters rather than explicitly alphabetic primary subtags. It is not a complete BCP 47 validator and can reject legitimate forms outside its grammar. A does not check the syntax of plain xsd:string language identifiers. A robust optional language-code diagnostic is a promising feature to borrow from B, but the grammar and treatment of private-use and grandfathered tags should be agreed first. Neither profile establishes that a language code accurately describes the linguistic content.

## 8. Global diagnostics in B: features worth considering

B has four useful diagnostic families beyond class-specific validation:

- DP_INVALID_OBJ / OP_INVALID_OBJ: detect resource objects of listed datatype properties and literal objects of other module predicates, even on untyped subjects. Useful as a supplementary layer after correcting the property inventory. A has a blind spot when a malformed predicate is used on an untyped or otherwise untargeted subject.
- NOT_LEMON_URI: checks terms in the five module namespaces against a hardcoded inventory. Useful for spelling errors, but version-sensitive; the inventory should be maintained or generated from a pinned vocabulary release. It is not a check of arbitrary external URIs.
- BNODE: warns for blank-node subjects with predicates other than rdf:first/rest. Blank nodes are legitimate RDF resources and A deliberately accepts them. B's query may produce several results per blank node. This is best considered an optional publication-policy diagnostic, not a general structural requirement.
- UNRECOGNIZED: reports predicates outside the module namespaces, RDF/RDFS/OWL and LexInfo 2.0 unless declared owl:AnnotationProperty. This can flag legitimate SKOS, Dublin Core, PROV, LexInfo 3.0 and project-specific properties. The Info severity makes it advisory, but the volume of results could obscure more relevant findings. A deliberately avoids this namespace restriction.

B's stable diagnostic codes (e.g. ENTRY_NO_CAN_FORM) are particularly valuable for regression testing, documentation and aggregation. A has descriptive messages and some named shapes but many anonymous property shapes. Adopting stable rule identifiers would improve A's reporting without changing validation semantics.

## 9. Predicted differential test cases

Use minimal Turtle fixtures with all unrelated mandatory conditions satisfied where possible. The table describes the relevant diagnostic, not the total number of results; B may emit additional Info or Warning results. Prefixes use the standard module namespaces.

| Fixture or modification | A | B |
|---|---|---|
| Typed entry with valid otherForm only | No missing-form result | ENTRY_NO_CAN_FORM warning |
| Typed entry with no forms | Minimum violation | ENTRY_NO_CAN_FORM warning |
| Typed entry with canonicalForm to untyped form having writtenRep | Class violation | No equivalent class result |
| Untyped subject with phoneticRep only | Normally not targeted | FORM_NO_REP violation |
| Typed sense, valid entry association, no reference | Warning | SENSE_NO_REF violation |
| Typed sense with inverse-only reference | No missing-reference result | SENSE_NO_REF violation |
| Typed sense with two references | Violation | SENSE_MANY_REF warning |
| Typed concept set without members | Qualified minimum violation | No equivalent rule |
| Typed component with two resource correspondsTo values | No cardinality result | COMPONENT_MANY_ELEM violation |
| Typed Translation with one endpoint | Minimum violation | No equivalent rule |
| Typed lexicon with valid language and no entries | Warning | LEXICON_EMPTY violation |
| Typed lexicon with lexicalEntries 10 | No statistical result | NO_LANG violation |
| Typed lexicalization set with referenceDataset IRI | No resource-kind result | DP_INVALID_OBJ violation |
| Valid blank-node form | No blank-node policy result | BNODE warning |
| Valid resource with skos:definition | No unknown-predicate result | UNRECOGNIZED Info unless exempted |

Example isolating the numerical discrepancy:

```turtle
@prefix lime: <http://www.w3.org/ns/lemon/lime#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix : <https://example.org/test/> .
:lex a lime:Lexicon ; lime:language "en" ; lime:entry :cat ; lime:lexicalEntries 1 .
:cat a ontolex:LexicalEntry ; rdfs:label "cat"@en ; lime:language "en" ; ontolex:canonicalForm :form .
:form a ontolex:Form ; ontolex:writtenRep "cat"@en .
```

A should accept this fixture; B should report NO_LANG for lexicalEntries. This prediction must be confirmed by execution.

## 10. Comparative experimental protocol

1. Freeze both Turtle snapshots, record SHA-256 checksums, software versions and dataset provenance.
2. Parse both graphs and run Meta-SHACL; record any engine limitations rather than silently dropping unsupported features.
3. Run both using the same RDFLib/pySHACL versions, no inference, advanced features enabled for B (or both), and warnings and infos not ignored. Do not mix in ontology triples without documenting that choice.
4. Execute the differential fixtures above and then our existing regression fixtures. Record source shape, diagnostic code, focus node, path, value, severity and constraint component. Compare equivalent rule intentions rather than requiring identical counts.
5. Run both on the same CHAMUçA snapshot and several independent datasets. Separate structural violations, completeness recommendations, namespace diagnostics and potential false positives.
6. Review representative results manually with the coauthors. Record decisions and add regression fixtures for agreed changes.

Illustrative invocation (not executed here):

```python
from rdflib import Graph
from pyshacl import validate
for filename in ["ontolex-shapes-v1.ttl", "ontolex-shapes (1).ttl"]:
    data = Graph().parse("fixture.ttl", format="turtle")
    shapes = Graph().parse(filename, format="turtle")
    conforms, report, text = validate(
        data_graph=data, shacl_graph=shapes, inference="none",
        advanced=True, allow_warnings=False, allow_infos=False,
        abort_on_first=False)
    print(filename, conforms, text)
```

Check SPARQL prefix resolution explicitly, especially the rdf:first/rest references in B's blank-node query. Turtle namespace declarations and SPARQL prefix declarations are not interchangeable in every execution environment. Also check severity placement: B correctly notes that severity on a SPARQL constraint blank node is not the standard shape-level severity mechanism; its warning and info shapes put severity on the node shape itself. Do not assume portability across engines without testing.

Our earlier CHAMUçA run with A yielded zero violations and 233 warnings (127 missing references and 106 missing labels). This is not a comparison with B: no matched run of B has been performed here. The dataset size and language were not confirmed in the supplied results. Our locally passing regression suite is also not a substitute for a constraint coverage audit.

## 11. Proposed discussion agenda and priorities

| Priority | Topic | Suggested action |
|---|---|---|
| High | Numerical LIME properties and referenceDataset in B | Confirm with fixtures; correct classification |
| High | isLexicalizedSenseOf targeting in B | Confirm direction and fix if reproduced |
| High | Reference existence and cardinality | Agree intended profile and severity; support inverse paths |
| High | Targeting and explicit types | Agree baseline policy and optional untyped-node diagnostics |
| Medium | Canonical forms, labels, language, empty lexicons | Separate general requirements from editorial recommendations |
| Medium | Concept, Synsem, Decomp, Vartrans and LIME coverage | Review A's structural constraints against specifications |
| Medium | Stable rule codes | Adopt shared identifiers and map equivalent diagnostics |
| Medium | Language code syntax | Design and test a standards-aware optional check |
| Low / optional | Blank nodes and external predicates | Keep as configurable publication diagnostics |

A useful convergence strategy would be a common Core structural profile plus optional diagnostic profiles for ontology lexicalization, dictionary completeness and publication hygiene. This would preserve B's broad diagnostic reach and A's linguistically motivated structural checks without forcing every project to adopt the same editorial assumptions. It is a proposal, not an agreed design.

## 12. Conclusion

The main difference is the purpose of the implementations. B translates an existing procedural validator, preserving its diagnostic vocabulary and much of its heuristic behaviour. A builds a reusable structural validation profile from the model documentation, with particular attention to alternative representations and heterogeneous lexicographic practices. B's broad property-based checks and stable codes are strengths; A's class constraints, inverse paths and dedicated module coverage are complementary strengths. The numerical LIME checks, referenceDataset classification and apparent inverse-direction targeting error are concrete candidates for technical correction. Other differences require agreement on what a general-purpose OntoLex validator should promise.

The next step should be a joint differential test suite, not an immediate merger. The two supplied files remain unchanged.

## References and source files

- Supplied snapshots: `ontolex-shapes-v1.ttl`; `ontolex-shapes (1).ttl` (including inline implementation notes).
- [SHACL4OntoLex repository](https://github.com/anasfkhan81/SHACL4OntoLex).
- [OntoLex validator repository](https://github.com/ontolex/ontolex-validator) (identified in B's comments; not fetched for this report).
- [Lexicon Model for Ontologies, 2016](https://www.w3.org/2016/05/ontolex/).
- [SHACL Recommendation](https://www.w3.org/TR/shacl/).
- [SHACL Advanced Features](https://www.w3.org/TR/shacl-af/).
- [BCP 47 / RFC 5646](https://www.rfc-editor.org/rfc/rfc5646).
