# SHACL4OntoLex

## Purpose and scope

This document develops and motivates SHACL constraints for validating linguistic linked data represented using OntoLex-lemon. It follows the numbering and organisation of the *Lexicon Model for Ontologies: Community Report, 10 May 2016* (CR from hereon in). 

The objective is not to reproduce OWL semantics mechanically in SHACL, but to establish explicit, justified validation requirements for lexical data. Under the open-world assumption, missing information need not constitute an OWL inconsistency; a SHACL profile can nevertheless require that information to be present in the graph being validated.

**Status:** First drafting phase in progress. Sections 3.1–7.7 of the CR covered; section 8 deliberately excluded from systematic validation. Consolidation, ontology cross-checks and validation engine testing pending.
## Contributors

- Fahad Khan, Consiglio Nazionale delle Ricerche - Istituto di Linguistica Computazionale 

## Sources

- [OntoLex-lemon Community Report (10 May 2016)](https://www.w3.org/2016/05/ontolex/) — supplied PDF, primary source for section numbering and modelling guidance.
- `ontolex.rdf` — supplied OWL ontology for the core module.
- `ontolex-shapes.ttl` — supplied example shapes, to guide naming, structure and style; not assumed to be a complete or approved validation profile.

## Methodology

For each candidate constraint, distinguish its provenance:

| Category | Meaning |
| --- | --- |
| OWL-derived | Motivated by a formal ontology axiom, with its validation interpretation stated explicitly. |
| Guideline-derived | Motivated by a requirement or recommendation in the report. |
| Additional | A data-quality requirement proposed by this project, not attributed to OntoLex itself. |

A constraint may have multiple sources. Record the precise guideline subsection and relevant OWL axiom, where available. Distinguish mandatory requirements from recommendations and optional profile-specific restrictions. Do not assume that missing explicit types, inverse triples or inferred statements are errors without first establishing the entailment policy.

Prefer SHACL Core where it expresses the intended constraint adequately. Use SHACL-SPARQL when necessary and justify its use. Agree on targeting, severity, messages, naming, entailment assumptions and handling of incomplete data as the work progresses. Keep the shapes graph open unless closure is explicitly justified.

### Agreed validation principles

- Avoid requiring RDFS or OWL inference wherever reasonably possible.
- Use warnings for mild guideline-derived checks, especially those dependent on external vocabularies.
- Do not impose restrictions on formally permitted representations unless motivated by the guidelines.

### Adaptation to Linguistic and Lexicographic Practices

A constraint formalised in OWL may also be associated with a `sh:Warning` severity level when formulated as a SHACL constraint, in cases where there is a concrete linguistic or lexicographic reason for doing so. Every exception must be explicitly motivated and documented. 

### Validation of Property Domains

OWL property domain axioms are not automatically translated into SHACL constraints. The absence of an explicit subclass relation with respect to a given class does not necessarily constitute an error in data modelling.  Specific constraints are introduced into a domain only when they respond to concrete requirements for the validation of linguistic data, allowing for a certain flexibility in the use of the model and its integration with other ontologies. 

### Section template

Each agreed subsection will contain the following, as applicable:

1. **Guideline and scope** — relevant classes, properties and source passages.
2. **OWL formalisation** — relevant axioms and any differences from the report.
3. **Validation requirements and motivation** — what is checked, why, and provenance.
4. **SHACL shapes** — fenced `turtle` blocks containing the agreed implementation.
5. **Validation examples** — conforming and non-conforming RDF, with expected results and actual test results distinguished.
6. **Design decisions and limitations** — entailment, severity, exceptions, dependencies and unresolved questions.

Only agreed shapes will be incorporated into the substantive sections. A cumulative Turtle shapes file can be maintained alongside this document. Test status will be recorded separately from agreement status.

## Guideline coverage

The headings below reproduce the CR's substantive section numbering. Sections 1–2 and 11 are introductory or administrative and are not assigned shape sections. Section 8 is deliberately excluded from systematic validation; see the rationale below. Sections 9 and 10 are deferred and outside the scope of the current work.

## 3. Core

### 3.1 Lexical Entries

**Status:** Proposed by FK ; not yet tested with a SHACL engine.

#### CR and OWL formalisation

Section 3.1 of the CR defines lexical entries as "\[units\] of analysis" grouping "grammatically related" forms and " a set of base meanings that are associated with these form", with a single part of speech, morphological pattern, etymology and set of senses. The report and supplied OWL ontology specify the following restrictions (Manchester syntax):

```text
ontolex:lexicalForm min 1 ontolex:Form
ontolex:canonicalForm max 1 ontolex:Form
```

The ontology also makes `canonicalForm` and `otherForm` subproperties of `lexicalForm`.

#### Validation requirements and motivations

| Requirement                                                                                          | Provenance                                         | Severity  |
| ---------------------------------------------------------------------------------------------------- | -------------------------------------------------- | --------- |
| At least one form through any of the three form properties; values must be resources of class `Form` | OWL and guidelines                                 | Violation |
| At most one canonical form                                                                           | OWL and guidelines                                 | Violation |
| At most one explicit `lexinfo:partOfSpeech` value                                                    | Guideline-derived; LexInfo-specific implementation | Warning   |

OWL permits an existentially required form to remain unnamed under the open-world assumption; SHACL requires an accessible value. OWL may identify two canonical form individuals, whereas SHACL counts distinct RDF value nodes. The alternative path accommodates the OntoLex subproperties without requiring inferred superproperty triples.

#### SHACL shape

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix lexinfo: <http://www.lexinfo.net/ontology/3.0/lexinfo#> .

<LexicalEntryShape> a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property [
        sh:name "Lexical Forms" ;
        sh:description "A lexical entry must be associated with at least one lexical form, either directly via lexicalForm or via canonicalForm or otherForm." ;
        sh:path [ sh:alternativePath (
            ontolex:lexicalForm ontolex:canonicalForm ontolex:otherForm
        ) ] ;
        sh:class ontolex:Form ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:minCount 1 ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Canonical Form" ;
        sh:description "A lexical entry may be associated with at most one canonical form." ;
        sh:path ontolex:canonicalForm ;
        sh:class ontolex:Form ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:maxCount 1 ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Part of Speech" ;
        sh:description "A lexical entry should not be associated with more than one part of speech." ;
        sh:path lexinfo:partOfSpeech ;
        sh:maxCount 1 ;
        sh:severity sh:Warning ;
    ] .
```

#### Expected validation results

Assuming correctly typed form resources and no other errors:

| Case                                       | Expected result |
| ------------------------------------------ | --------------- |
| No form                                    | Violation       |
| One canonical form                         | No result       |
| Only otherForm or lexicalForm              | No result       |
| Two distinct canonical forms               | Violation       |
| No part of speech                          | No result       |
| Two distinct LexInfo part-of-speech values | Warning         |

#### Design decisions and limitations

No canonical form is required: a lexical entry may have no single privileged lemma. No part of speech is required either. The warning counts RDF nodes, not distinct linguistic categories; hierarchical or equivalent POS values can therefore trigger it. LexInfo 3.0 is provisionally used for the prefix; other vocabulary versions are not covered. SHACL warnings can still affect the overall conformance flag depending on validator policy. Class checks and subclass targeting require the relevant type and subclass statements to be accessible; the alternative path does not eliminate all dependencies on schema information. No tokenisation-based restrictions or mandatory subclass classification are imposed. Morphological pattern and etymology constraints are deferred. The original evokes and denotes constraints will be reviewed in subsequent sections, not discarded.


### 3.2 Forms

#### Requirements and Motivations

Every instance of `ontolex:Form` must have at least one written representation (`ontolex:writtenRep`) according to Section 3.2 of the CR. The properties `writtenRep`, `phoneticRep` and `representation`have `rdf:langString` as Range. The property `ontolex:morphologicalPattern` is an Object Property, it must therefore have an RDF resource as its value- The definition of `LexicalEntry` given in Section 3.1 of the CR states that individuals of this class have a single morphological pattern; the presence of more than one such individual generates a warning . The CR recommends the use of  `rdfs:label` "to indicate the canonical form in addition to the property `canonicalForm` to ensure compatibility with RDFS-based systems that expect an RDFS label". The absence of such a label in this case generates a warning.


#### Provenance of Constraints

| Constraint                                   | Provenance | Severity  |
| -------------------------------------------- | ---------- | --------- |
| At least one written representation          | OWL, CR    | Violation |
| Representations must be of type `langString` | OWL, CR    | Violation |
| Morphological Patterns must be RDF resources | OWL, CR    | Violation |
| One Morphological Pattern per resource       | CR         | Violation |
| Label in addition to a canonical form        | CR         | Warning   |

#### Shape SHACL

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .


<FormShape> a sh:NodeShape ;
    sh:targetClass ontolex:Form ;
    sh:property [
        sh:name "Written Representation" ;
        sh:path ontolex:writtenRep ;
        sh:datatype rdf:langString ;
        sh:minCount 1 ;
        sh:message "A form must have at least one written representation expressed as a language-tagged string. A phonetic representation alone is insufficient to satisfy this requirement." ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Phonetic Representation" ;
        sh:path ontolex:phoneticRep ;
        sh:datatype rdf:langString ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Representation" ;
        sh:path ontolex:representation ;
        sh:datatype rdf:langString ;
        sh:severity sh:Violation ;
    ] .

# Extension of the shape defined in section 3.1
<LexicalEntryShape>
    sh:property [
        sh:name "Morphological Pattern" ;
        sh:path ontolex:morphologicalPattern ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Morphological Pattern Cardinality" ;
        sh:path ontolex:morphologicalPattern ;
        sh:maxCount 1 ;
        sh:severity sh:Warning ;
    ] .

<CanonicalFormLabelShape> a sh:NodeShape ;
    sh:targetSubjectsOf ontolex:canonicalForm ;
    sh:property [
        sh:name "Lexical Entry Label" ;
        sh:path rdfs:label ;
        sh:minCount 1 ;
        sh:severity sh:Warning ;
    ] .

```

#### Expected validation results

| Case                                | Result    |
| ----------------------------------- | --------- |
| Phonetic representation only        | Violation |
| Representation without language tag | Violation |
| No phonetic representation          | No result |
| Literal as a morphological pattern  | Violation |
| More than one morphological pattern | Warning   |
| No morphological pattern            | No result |
| Canonical form without label        | Warning   |
| No canonical form, but one form     | No result |

#### Design Decisions and Limitations

Orthographic variants must be represented by distinct values of `writtenRep` of the same form, while different grammatical realisations of must be realised by distinct forms. There is no automatic constraint to this effect. Without additional linguistic information it is not possible to distinguish these cases in a realiable way.  There is no warning of the use of `lexicalForm` notwithstanding the preference expressed in the CR for `canonicalForm` and `otherForm`. Subproperties of these introduced by other aren't identifiable without the use of inference.

### 3.3 Semantics

**Status:** Proposed by FK; not yet tested with a SHACL engine.

#### CR and OWL formalisation

The object property `ontolex:denotes`, as described in Section 3.3 of the CR, links a lexical entry to an ontological resource according to the  *semantics by reference* paradigm. The domain is `ontolex:LexicalEntry`, the range is `rdfs:Resource`and the inverse property is `ontolex:isDenotedBy`. The property chain `ontolex:sense` / `ontolex:reference` implies `ontolex:denotes`, but the contrary doesn't necessarily hold.

#### Validation requirements and motivations

| Requirements                                                              | Provenance                                | Severity  |
| ------------------------------------------------------------------------- | ----------------------------------------- | --------- |
| The values of `denotes` must be IRIs or blank nodes                       | OWL: object property definition           | Violation |
| The values of `isDenotedBy` must be resources of the class `LexicalEntry` | OWL: range and object property definition | Violation |

We do not associate any specific kind of OWL entity with a denoted resource: it can be an individual, a class, or a property. No cardinality constraints have been introduced either.

#### Shape SHACL

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .

<LexicalEntryShape>
    sh:property [
        sh:name "Denotes" ;
        sh:description "Relates a lexical entry to an ontological resource that represents its meaning." ;
        sh:path ontolex:denotes ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:denotes must be an IRI or a blank node, not a literal." ;
        sh:severity sh:Violation ;
    ] .

<IsDenotedByShape> a sh:NodeShape ;
    sh:targetSubjectsOf ontolex:isDenotedBy ;
    sh:property [
        sh:name "Is Denoted By" ;
        sh:description "Relates an ontological resource to a lexical entry that denotes it." ;
        sh:path ontolex:isDenotedBy ;
        sh:class ontolex:LexicalEntry ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:isDenotedBy must be a lexical entry." ;
        sh:severity sh:Violation ;
    ] .
```

#### Expected validation results

| Case                                            | Expected result |
| ----------------------------------------------- | --------------- |
| No explicit denotation                          | Conforms        |
| One or more resources denoted                   | Conforms        |
| A literal is the denotation of a lexical entry  | Violation       |
| Denotation represented only via sense/reference | Conforms        |
| The value of isDenotedBy isn't a lexical entry  | Violation       |

#### Design Decisions and Limitations

The existence of chains of properties allows us to infer further denotation relations between resources but does not require that these be explicitly asserted, nor do we require the explicit assertion of inverse properties. We do not require equivalence between the set of denotations explicitly asserted and that which can be reached via a chain. 

In accordance with the agreed permissive approach to domains, no standalone shape is introduced to validate the domain of `denotes`. Consequently, the constraint on its values applies to the entries selected by `LexicalEntryShape`, and not necessarily to all subjects of the property. The class constraint on `isDenotedBy`, on the other hand, remains a range check. The results are expected but have not yet been experimentally verified.

### 3.4 Lexical Sense & Reference

**Status:** Proposed by FK; not yet tested with a SHACL engine.

#### CR and OWL formalisation

The lexical sense (`ontolex:LexicalSense`) represents the "reification of a pair of a uniquely determined lexical entry and a uniquely determined ontology entity it refers to": that is, the specification requires exactly one lexical entry (`isSenseOf`) and exactly one referent (`reference`). The corresponding inverse properties are `sense` and `isReferenceOf`, respectively. The domain of `reference` also includes `synsem:OntoMap`. This is described in Section 3.4 of the CR. 
#### Validation requirements and motivations

| Requirement                                                        | Provenance                           | Severity  |
| ------------------------------------------------------------------ | ------------------------------------ | --------- |
| Exactly one lexical entry associated with the sense                | OWL, CR                              | Violation |
| Exactly one referent, represented by an RDF resource               | OWL: cardinality and object property | Violation |
| Values of `sense` belonging to `LexicalSense`                      | OWL: range                           | Violation |
| Values of `isReferenceOf` belonging to `LexicalSense` or `OntoMap` | OWL: range                           | Violation |

The alternative and inverse paths make it possible to verify cardinalities without explicitly asserting the inferences derived via `owl:inverseOf`. If both directions identify the same node, it is counted only once; if they identify distinct nodes, a violation of the maximum cardinality is detected.

The requirement for an ontological referent may be problematic when representing traditional lexicographic resources, in which meaning may be expressed through a natural-language definition without identifying an ontological entity. For this reason, the absence of a referent generates a warning, even though it constitutes non-compliance with the formal specification. The maximum cardinality and the prohibition against using literals, on the other hand, remain constraints with severity `sh:Violation`.

#### Shape SHACL

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix synsem: <http://www.w3.org/ns/lemon/synsem#> .

<LexicalSenseShape> a sh:NodeShape ;
    sh:targetClass ontolex:LexicalSense ;
    sh:property [
        sh:name "Associated Lexical Entry" ;
        sh:description "Each lexical sense must be associated with exactly one lexical entry." ;
        sh:path [ sh:alternativePath (
            ontolex:isSenseOf
            [ sh:inversePath ontolex:sense ]
        ) ] ;
        sh:class ontolex:LexicalEntry ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:message "A lexical sense must be associated with exactly one lexical entry, either through isSenseOf or through the inverse of sense." ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Reference Existence" ;
        sh:description "A lexical sense should refer to an ontological resource." ;
        sh:path [ sh:alternativePath (
            ontolex:reference
            [ sh:inversePath ontolex:isReferenceOf ]
        ) ] ;
        sh:minCount 1 ;
        sh:message "No ontological reference has been specified for this lexical sense. Although OntoLex formally requires a reference, its absence may be justified in traditional lexicographic resources." ;
        sh:severity sh:Warning ;
    ] ;
    sh:property [
        sh:name "Reference Cardinality and Node Kind" ;
        sh:path [ sh:alternativePath (
            ontolex:reference
            [ sh:inversePath ontolex:isReferenceOf ]
        ) ] ;
        sh:maxCount 1 ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "A lexical sense must not refer to more than one ontological resource, and its reference must not be a literal." ;
        sh:severity sh:Violation ;
    ] .

<LexicalEntryShape>
    sh:property [
        sh:name "Lexical Sense" ;
        sh:description "The sense property relates a lexical entry to one of its lexical senses." ;
        sh:path ontolex:sense ;
        sh:class ontolex:LexicalSense ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:sense must be a lexical sense." ;
        sh:severity sh:Violation ;
    ] .

<IsReferenceOfShape> a sh:NodeShape ;
    sh:targetSubjectsOf ontolex:isReferenceOf ;
    sh:property [
        sh:name "Is Reference Of" ;
        sh:path ontolex:isReferenceOf ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:or (
            [ sh:class ontolex:LexicalSense ]
            [ sh:class synsem:OntoMap ]
        ) ;
        sh:message "The value of ontolex:isReferenceOf must be either a lexical sense or an ontological mapping." ;
        sh:severity sh:Violation ;
    ] .
```
#### Expected Results

| Case                                                               | Outcome with respect to the constraints in this section |
| ------------------------------------------------------------------ | ------------------------------------------------------- |
| Sense with no associated lexical entry                             | Violation                                               |
| Sense associated with multiple lexical entries                     | Violation                                               |
| Sense with no referent, even when a definition is present          | Warning                                                 |
| Sense with multiple referents                                      | Violation                                               |
| Literal referent                                                   | Violation                                               |
| Referent expressed only through `isReferenceOf`                    | Conforms                                                |
| Relationship with the lexical entry expressed only through `sense` | Conforms                                                |
| Both directions of the same relationship explicitly stated         | Conforms                                                |
| Lexical entry with no senses                                       | Conforms                                                |
| Value of `isReferenceOf` belonging to `synsem:OntoMap`             | Conforms                                                |

#### Decisions and Limitations

No independent domain constraints are introduced, nor is the explicit assertion of inverse properties required. The cardinality constraints relating to `reference` apply here to lexical senses; those relating to `OntoMap` are deferred to Section 4. Class checks require class membership to be identifiable in the data graph.

### 3.5 Usage

#### Formal Specification and Constraint Provenance

The property `ontolex:usage` is defined as an `owl:ObjectProperty`, with `ontolex:LexicalSense` as its domain and `rdfs:Resource` as its range. No cardinality restrictions are specified. The constraint derives from the formal OWL specification and complements the shape already defined for lexical senses.

#### Motivation

The property `ontolex:usage` makes it possible to enrich the representation of a lexical sense with information concerning usage conditions, linguistic register, connotations, and nuances of meaning that are not necessarily represented in the reference ontology. Indeed, two lexical entries may refer to the same ontological entity while exhibiting significant differences from a semantic or pragmatic perspective.

The CR does not prescribe any particular method for representing usage conditions. These may be described through natural-language expressions or through resources belonging to controlled vocabularies or other ontologies.

The proposed SHACL constraint therefore only checks that the property value is an IRI or a blank node, in accordance with its definition as an object property. No additional constraints are introduced regarding the internal structure, typing, or cardinality of the associated resources.elea
#### Shape SHACL

```turtle
<LexicalSenseShape>
    sh:property [
        sh:name "Usage" ;
        sh:description """
            Relates a lexical sense to a resource
            describing usage conditions or pragmatic
            implications associated with that sense.
        """ ;
        sh:path ontolex:usage ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message """
            The value of ontolex:usage must be an
            RDF resource (an IRI or a blank node),
            not a literal.
        """ ;
        sh:severity sh:Violation ;
    ] .
```

#### Validation Example

Example that confirms to the constraint on `usage`, with a description in natural language
```turtle
:fleuve_sense a ontolex:LexicalSense ;
    ontolex:reference dbo:River ;
    ontolex:usage [
        rdf:value "A river that flows into the sea."@en
    ] .
```

Another example confirming to this constraint:

```turtle
:sense1 a ontolex:LexicalSense ;
    ontolex:usage :ColloquialRegister .
```

Non-conforming example, with a literal usage

```turtle
:sense1 a ontolex:LexicalSense ;
    ontolex:usage "Colloquial"@en .
```

#### Expected Results


| Case                                                                 | Outcome with respect to the constraint in this section alone |
| -------------------------------------------------------------------- | ------------------------------------------------------------ |
| No information relating to usage                                     | Conforms                                                     |
| One or more associated resources                                     | Conforms                                                     |
| Value consisting of an IRI                                           | Conforms                                                     |
| Value consisting of a blank node                                     | Conforms                                                     |
| Value consisting of a literal                                        | Violation                                                    |
| Resource without an explicit type                                    | Conforms                                                     |
| Resource without `rdf:value`                                         | Conforms                                                     |
| Textual description of the resource without a language specification | Conforms                                                     |

#### Decisions and Limitations

No independent constraints are introduced on the domain, nor is the use of any specific vocabulary required. Compliance with this constraint does not guarantee the linguistic correctness of the information relating to the conditions of use, or its relevance to the lexical meaning. Verifying these aspects would require additional linguistic knowledge and, potentially, specific constraints for the vocabularies being used.

### 3.6 Lexical Concept

#### Specification and Rationale

The class `ontolex:LexicalConcept` (a subclass of `skos:Concept`) makes it possible to "express the fact that a certain lexical entry evokes a certain mentalconcept". As stated in Section 3.6 of the CR, the class "represents _a mental abstraction, concept or unit of thought that can be lexicalized by a given collection of senses_" This distinction is particularly relevant in digital lexicography and in the representation of onomasiological resources, such as wordnets.

|Property|Domain|Range|
|---|---|---|
|`ontolex:evokes`|LexicalEntry|LexicalConcept|
|`ontolex:isEvokedBy`|LexicalConcept|LexicalEntry|
|`ontolex:lexicalizedSense`|LexicalConcept|LexicalSense|
|`ontolex:isLexicalizedSenseOf`|LexicalSense|LexicalConcept|
|`ontolex:concept`|Resource|LexicalConcept|
|`ontolex:isConceptOf`|LexicalConcept|Resource|

The constraints validate the ranges of the six properties (provenance: OWL; severity: `sh:Violation`). It is not required that every lexical concept be associated with an entry, a sense, or an ontological referent. This makes it possible to represent conceptual inventories independently of their lexicalizations, resources under development, and lexical gaps.

The materialization of the `ontolex:sense` / `ontolex:isLexicalizedSenseOf` chain, from which `ontolex:evokes` can be inferred, is not required, nor is the materialization of inverse properties. The original constraint on `evokes` is retained, but its severity is raised from warning to violation.

#### Shapes

```turtle
<LexicalEntryShape>
    sh:property [
        sh:name "Evokes" ;
        sh:description "Relates a lexical entry to a lexical concept that it evokes." ;
        sh:path ontolex:evokes ;
        sh:class ontolex:LexicalConcept ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:evokes must be a lexical concept." ;
        sh:severity sh:Violation ;
    ] .

<LexicalSenseShape>
    sh:property [
        sh:name "Is Lexicalized Sense Of" ;
        sh:path ontolex:isLexicalizedSenseOf ;
        sh:class ontolex:LexicalConcept ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:isLexicalizedSenseOf must be a lexical concept." ;
        sh:severity sh:Violation ;
    ] .

<LexicalConceptShape> a sh:NodeShape ;
    sh:targetClass ontolex:LexicalConcept ;
    sh:property [
        sh:name "Is Evoked By" ;
        sh:path ontolex:isEvokedBy ;
        sh:class ontolex:LexicalEntry ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:isEvokedBy must be a lexical entry." ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Lexicalized Sense" ;
        sh:path ontolex:lexicalizedSense ;
        sh:class ontolex:LexicalSense ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:lexicalizedSense must be a lexical sense." ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Is Concept Of" ;
        sh:path ontolex:isConceptOf ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:isConceptOf must be an RDF resource, not a literal." ;
        sh:severity sh:Violation ;
    ] .

<ConceptPropertyShape> a sh:NodeShape ;
    sh:targetSubjectsOf ontolex:concept ;
    sh:property [
        sh:name "Concept" ;
        sh:path ontolex:concept ;
        sh:class ontolex:LexicalConcept ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "The value of ontolex:concept must be a lexical concept." ;
        sh:severity sh:Violation ;
    ] .
```
### ConceptSet: Discrepancy in the Formal Specification

The equivalence axiom in the provided OWL specification (and in the CR in Section 3.6) is `skos:inScheme min 1 ontolex:LexicalConcept`. However, the direction of the relationship illustrated in the CR examples requires the inverse property: it is the concept that belongs to the scheme, not vice versa. The guidelines also indicate `void:Dataset` as a superclass, an axiom that is absent from the class definition in the provided OWL file.

The interpretation suggested by the natural-language description and RDF examples is therefore preferred over a literal reproduction of the OWL axiom. The constraint corresponds to the restriction `inverse skos:inScheme min 1 ontolex:LexicalConcept`. The use of `sh:inversePath` makes it possible to identify the concepts belonging to the set, while `sh:qualifiedMinCount` verifies that at least one of them is a lexical concept, without excluding other types of members. Provenance: corrective interpretation of the guidelines and the OWL axiom; severity: `sh:Violation`.

```turtle
<ConceptSetShape> a sh:NodeShape ;
    sh:targetClass ontolex:ConceptSet ;
    sh:property [
        sh:name "Concept Set Membership" ;
        sh:description "A concept set must contain at least one lexical concept." ;
        sh:path [ sh:inversePath skos:inScheme ] ;
        sh:qualifiedValueShape [ sh:class ontolex:LexicalConcept ] ;
        sh:qualifiedMinCount 1 ;
        sh:message "A concept set must contain at least one lexical concept linked to it through skos:inScheme." ;
        sh:severity sh:Violation ;
    ] .
```

#### Examples and Expected Results

```turtle
:conceptLexicon a ontolex:ConceptSet .
:consumption1 a ontolex:LexicalConcept ;
    skos:inScheme :conceptLexicon .
```

This example satisfies the membership constraint. A set containing no lexical concepts, on the other hand, generates a violation.

| Case                                               | Expected Result |
| -------------------------------------------------- | --------------- |
| Concept with no entries, senses, or referents      | Conforms        |
| Entry that evokes multiple concepts                | Conforms        |
| Concept lexicalized by multiple senses             | Conforms        |
| Literal as the value of `evokes` or `isConceptOf`  | Violation       |
| Incorrect class of the value of `lexicalizedSense` | Violation       |
| ConceptSet with no lexical concepts                | Violation       |
| ConceptSet with lexical concepts and other members | Conforms        |
| Lexical concept with no ConceptSet                 | Conforms        |

#### **Decisions and Limitations**

The warning from Section 3.4 for senses lacking an ontological referent is retained, even when they are associated with a lexical concept: the two relationships are not interchangeable in the OntoLex specification. No SKOS definitions, explicit superclass assertions, or additional domain constraints are imposed. General SKOS validation remains outside the scope of this work.

The discrepancy concerning ConceptSet illustrates how constraint definition can contribute to identifying potential inconsistencies in the ontological specification. 
## 4. Syntax and Semantics (synsem)

**Status:** Proposed by FK; experimental verification pending.

Compared with the Core module, a less restrictive approach is adopted for the synsem module. Structures representing syntactic information and correspondences between syntax and semantics address specialized requirements that are not necessarily shared by all lexical resources. Priority is given to the structural correctness of the information actually represented, avoiding requirements for descriptive completeness. Some formal characteristics, including inverse functionality, are not translated into constraints. The proposals are based on the content of the CR; the synsem-specific OWL file has not yet been verified.

### 4.1 Syntactic Frames

The presence of syntactic frames or any specific number of arguments is not required. The ranges of the properties used are checked. The inverse functionality of `synsem:synBehavior` is not enforced, allowing frames to be reused. The materialization of `synsem:synArg` is not required when specialized subproperties are used, nor is there an attempt to enumerate all external subproperties.

```turtle
@prefix synsem: <http://www.w3.org/ns/lemon/synsem#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<LexicalEntryShape>
    sh:property [
        sh:name "Syntactic Behaviour" ;
        sh:path synsem:synBehavior ;
        sh:class synsem:SyntacticFrame ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
    ] .

<SyntacticFrameShape> a sh:NodeShape ;
    sh:targetClass synsem:SyntacticFrame ;
    sh:property [
        sh:name "Syntactic Argument" ;
        sh:path synsem:synArg ;
        sh:class synsem:SyntacticArgument ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
    ] .
```

### 4.2 Ontology Mappings

Representing correspondences between syntax and semantics presupposes a level of formalization that may not be required by the objectives of a lexical resource. The structural correctness of any correspondences represented is checked, without imposing completeness requirements. The alternative path includes the indicated subproperties without requiring inference. The maximum cardinality of `ontoMapping` is treated as a warning; inverse functionality is not checked. A direct referent is not required for every mapping, also because semantics may be expressed through submappings.

```turtle
<OntoCorrespondenceShape> a sh:PropertyShape ;
    sh:name "Ontological Correspondence" ;
    sh:path [ sh:alternativePath (
        synsem:ontoCorrespondence synsem:isA
        synsem:subjOfProp synsem:objOfProp
    ) ] ;
    sh:class synsem:SyntacticArgument ;
    sh:nodeKind sh:BlankNodeOrIRI ;
    sh:severity sh:Violation .

<LexicalSenseShape>
    sh:property <OntoCorrespondenceShape> .

<OntoMapShape> a sh:NodeShape ;
    sh:targetClass synsem:OntoMap ;
    sh:property <OntoCorrespondenceShape> ;
    sh:property [
        sh:name "Ontology Mapping" ;
        sh:path synsem:ontoMapping ;
        sh:class ontolex:LexicalSense ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Ontology Mapping Cardinality" ;
        sh:path synsem:ontoMapping ;
        sh:maxCount 1 ;
        sh:severity sh:Warning ;
    ] ;
    sh:property [
        sh:name "Ontological Reference" ;
        sh:path [ sh:alternativePath (
            ontolex:reference [ sh:inversePath ontolex:isReferenceOf ]
        ) ] ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:maxCount 1 ;
        sh:severity sh:Violation ;
    ] .

<SyntacticArgumentShape> a sh:NodeShape ;
    sh:targetClass synsem:SyntacticArgument ;
    sh:property [
        sh:name "Syntactic Marker" ;
        sh:path synsem:marker ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
    ] .
```

### 4.3 Complex Ontology Mappings / Submappings

For `submap`, the range is checked, without checking for cycles, semantic completeness, or a minimum number of submappings. For `optional`, the Boolean datatype is checked. The presence of multiple values is reported as a warning, as an additional data quality constraint: the count concerns distinct RDF nodes and does not necessarily correspond to semantically different Boolean values.

```turtle
<OntoMapShape>
    sh:property [
        sh:name "Ontology Submapping" ;
        sh:path synsem:submap ;
        sh:class synsem:OntoMap ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
    ] .

<SyntacticArgumentShape>
    sh:property [
        sh:name "Optional Argument" ;
        sh:path synsem:optional ;
        sh:datatype xsd:boolean ;
        sh:severity sh:Violation ;
    ] ;
    sh:property [
        sh:name "Optional Argument Cardinality" ;
        sh:path synsem:optional ;
        sh:maxCount 1 ;
        sh:severity sh:Warning ;
    ] .
```

### 4.4 Conditions

As with `ontolex:usage`, the nature of the values is checked without imposing any particular formalization of the conditions. Typing as `owl:Class` is not required, nor is the satisfiability of the conditions with respect to the reference ontology checked.

```turtle
<LexicalSenseShape>
    sh:property [
        sh:name "Semantic Conditions" ;
        sh:path [ sh:alternativePath (
            synsem:condition synsem:propertyDomain synsem:propertyRange
        ) ] ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:message "Semantic conditions must be represented by RDF resources, not literals." ;
        sh:severity sh:Violation ;
    ] .
```

#### Expected Results and Module Limitations

| Situation                                                 | Expected Result (synsem only) |
| --------------------------------------------------------- | ----------------------------- |
| Entry without a frame                                     | Conforms                      |
| Frame without explicitly declared arguments               | Conforms                      |
| Value of `synBehavior` belonging to an incompatible class | Violation                     |
| Mapping without a direct referent                         | Conforms                      |
| Mapping with multiple referents                           | Violation                     |
| Multiple values of `ontoMapping`                          | Warning                       |
| `optional` with a non-Boolean value                       | Violation                     |
| `optional` with both `true` and `false`                   | Warning                       |
| Condition represented by a literal                        | Violation                     |

The range and node-kind constraints derive from the interpretation of the specifications in the guidelines; the warning concerning the cardinality of `optional` is an additional design choice of this profile. No further domain constraints are introduced. 

**The directions, ranges, and characteristics of the properties must be compared with the synsem OWL file before the module can be considered final.**

## 5. Decomposition (decomp)

As with the last module, a minimal approach is adopted for the decomp module, limiting validation to checking the ranges of `decomp:subterm` and `decomp:constituent`, and the nature of the values of `decomp:correspondsTo`.

### 5.1 Subterms

The value of `decomp:subterm` is checked to ensure that it is a lexical entry, without requiring the presence of a decomposition or a minimum number of subterms.

```turtle
@prefix decomp: <http://www.w3.org/ns/lemon/decomp#> .

<LexicalEntryShape>
    sh:property [
        sh:path decomp:subterm ;
        sh:class ontolex:LexicalEntry ;
        sh:severity sh:Violation ;
        sh:message "A subterm must be a lexical entry." ;
    ] ;
    sh:property <ConstituentPropertyShape> .
```

### 5.2 Components

The shape relating to `decomp:constituent` is shared by lexical entries and components, allowing recursive decomposition. For `decomp:correspondsTo`, only literal values are excluded, in light of the discrepancy discussed in Section 5.3 of CR.

```turtle
<ConstituentPropertyShape> a sh:PropertyShape ;
    sh:path decomp:constituent ;
    sh:class decomp:Component ;
    sh:severity sh:Violation ;
    sh:message "A constituent must be a component." .

<ComponentShape> a sh:NodeShape ;
    sh:targetClass decomp:Component ;
    sh:property <ConstituentPropertyShape> ;
    sh:property [
        sh:path decomp:correspondsTo ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
        sh:message "A corresponding resource must not be a literal." ;
    ] .
```

### 5.3 Phrase Structure

The discrepancy between the formal definition of the range of `decomp:correspondsTo` in Section 5.2 of the guidelines and the use of `synsem:SyntacticFrame` as a value in Section 5.3 suggests that a less restrictive constraint should be adopted, excluding only the use of literal values.

No constraints are introduced regarding cardinality, domain, component ordering, cyclicity, component reuse, or the overall decomposition structure, thus allowing authors of lexical resources to represent such information at different levels of granularity. No SHACL-SPARQL constraints are introduced.

#### Expected Results and Limitations

| Situation                                                 | Expected Result (decomp only) |
| --------------------------------------------------------- | ----------------------------- |
| Entry without a decomposition                             | Conforms                      |
| Subterm belonging to an incompatible class                | Violation                     |
| Constituent belonging to an incompatible class            | Violation                     |
| `correspondsTo` with a literal value                      | Violation                     |
| `correspondsTo` with an IRI or blank node                 | Conforms                      |
| Components without ordering or an explicit correspondence | Conforms                      |

The results are expected outcomes and have not been verified using a SHACL engine. The decomp OWL file has not been independently verified.

## 6. Variation & Translation (vartrans)

As in the previous two sections a minimal profile is adopted, limited to the structural correctness of relationships and the distinction between lexical entries, lexical senses, and lexical concepts. All constraints are expressed in SHACL Core with severity `sh:Violation`.

### 6.1 Lexico-Semantic Relations

The ranges of direct relationships and the binary nature of reified relationships are checked. The alternative paths include the explicit subproperties of the module without requiring inference. No separate cardinality constraints are imposed on `source`, `target`, or `category`, nor is the presence of a category required.

```turtle
@prefix vartrans: <http://www.w3.org/ns/lemon/vartrans#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

<LexicalEntryShape>
    sh:property [
        sh:path vartrans:lexicalRel ;
        sh:class ontolex:LexicalEntry ;
        sh:severity sh:Violation ;
        sh:message "A lexical relation must point to a lexical entry." ;
    ] .

<LexicalSenseShape>
    sh:property [
        sh:path [ sh:alternativePath (vartrans:senseRel vartrans:translation) ] ;
        sh:class ontolex:LexicalSense ;
        sh:severity sh:Violation ;
        sh:message "A sense relation or translation must point to a lexical sense." ;
    ] .

<LexicalConceptShape>
    sh:property [
        sh:path vartrans:conceptRel ;
        sh:class ontolex:LexicalConcept ;
        sh:severity sh:Violation ;
        sh:message "A conceptual relation must point to a lexical concept." ;
    ] .

<LexicoSemanticRelationShape> a sh:NodeShape ;
    sh:targetClass vartrans:LexicoSemanticRelation, vartrans:LexicalRelation,
        vartrans:SenseRelation, vartrans:ConceptualRelation,
        vartrans:TerminologicalRelation, vartrans:Translation ;
    sh:property [
        sh:path [ sh:alternativePath (vartrans:relates vartrans:source vartrans:target) ] ;
        sh:minCount 2 ;
        sh:maxCount 2 ;
        sh:or ( [ sh:class ontolex:LexicalEntry ]
                [ sh:class ontolex:LexicalSense ]
                [ sh:class ontolex:LexicalConcept ] ) ;
        sh:severity sh:Violation ;
        sh:message "A lexico-semantic relation must relate exactly two lexical entries, senses or concepts." ;
    ] ;
    sh:property [
        sh:path vartrans:category ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:severity sh:Violation ;
        sh:message "A relation category must be an RDF resource." ;
    ] .

<LexicalRelationShape> a sh:NodeShape ;
    sh:targetClass vartrans:LexicalRelation ;
    sh:property [
        sh:path [ sh:alternativePath (vartrans:relates vartrans:source vartrans:target) ] ;
        sh:class ontolex:LexicalEntry ;
        sh:severity sh:Violation ;
        sh:message "A lexical relation must relate lexical entries." ;
    ] .

<SenseRelationShape> a sh:NodeShape ;
    sh:targetClass vartrans:SenseRelation, vartrans:TerminologicalRelation, vartrans:Translation ;
    sh:property [
        sh:path [ sh:alternativePath (vartrans:relates vartrans:source vartrans:target) ] ;
        sh:class ontolex:LexicalSense ;
        sh:severity sh:Violation ;
        sh:message "A sense relation must relate lexical senses." ;
    ] .

<ConceptualRelationShape> a sh:NodeShape ;
    sh:targetClass vartrans:ConceptualRelation ;
    sh:property [
        sh:path [ sh:alternativePath (vartrans:relates vartrans:source vartrans:target) ] ;
        sh:class ontolex:LexicalConcept ;
        sh:severity sh:Violation ;
        sh:message "A conceptual relation must relate lexical concepts." ;
    ] .
```

### **6.2 Translation**

#### **6.2.1 Translation as Shared Reference**

No additional constraints are introduced beyond those of the Core module. Sharing a reference does not require an explicit translation relationship.

#### **6.2.2 Translation as a Relation Between Lexical Senses**

The constraints in Section 6.1 already include `vartrans:translation` and `vartrans:Translation`. It is not checked whether the entries belong to different languages, nor is the sharing of an ontological reference required.

#### **6.2.3 Translatable As**

Only the range is checked, without requiring explicit symmetric triples or relationships between senses.

```
<LexicalEntryShape>
    sh:property [
        sh:path vartrans:translatableAs ;
        sh:class ontolex:LexicalEntry ;
        sh:severity sh:Violation ;
        sh:message "The target of translatableAs must be a lexical entry." ;
    ] .
```

#### **6.2.4 Translation Set**

The type of the grouped translations is checked, without imposing minimum cardinalities or provenance information.

```
<TranslationSetShape> a sh:NodeShape ;
    sh:targetClass vartrans:TranslationSet ;
    sh:property [
        sh:path vartrans:trans ;
        sh:class vartrans:Translation ;
        sh:severity sh:Violation ;
        sh:message "A translation set must contain translations." ;
    ] .
```

#### **Expected Results and Limitations**

|Case|Expected Result|
|---|---|
|Reified relation with two distinct resources of appropriate types|Conforms|
|Reified relation with one or three distinct endpoints|Violation|
|Translation between senses with the same language tag|No specific constraint|
|Literal category|Violation|
|Missing or multiple categories|No specific constraint|
|Empty translation set|No specific constraint|

No warnings are introduced. The results are expected outcomes and have not been verified using a SHACL engine. The vartrans OWL file has not been independently verified.

## **7. Metadata (lime)**

Prefixes used:

```
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix lime: <http://www.w3.org/ns/lemon/lime#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
```

### **7.1 Lexicon and Lexicon Metadata**

The lexicon constitutes a central structure of the model. A distinction is made between the correctness of values and the completeness of the graph: the absence of `lime:entry` generates a warning, since the graph may contain only metadata; values that are present, however, must be lexical entries. Exactly one value of `lime:language` is required per lexicon (formal restriction specified in Section 7.1). For lexical entries, the language is optional; multiple values generate an additional warning.

Both `xsd:language` (formal range) and `xsd:string` (as used in the guideline examples) are allowed. The language shape is also applied to ConceptSet and LexicalizationSet, in accordance with the declared domain. The use of external identifiers through Dublin Core is not required, nor is explicit typing as `void:Dataset`. The number of entries, when present, must be a non-negative integer; the lower bound is an additional requirement motivated by the nature of the count. The linguistic catalogue must be an RDF resource.

Verification of the syntax of language codes and consistency between the lexicon language, entry languages, and form tags is deferred, since subtags, transliterations, and equivalences between ISO codes must be taken into account. The declared count is not compared with the observed triples, which may represent a partial export.

```
<LexiconShape> a sh:NodeShape ;
    sh:targetClass lime:Lexicon ;
    sh:property [ sh:path lime:entry ; sh:minCount 1 ; sh:severity sh:Warning ;
        sh:message "A lexicon should contain at least one lexical entry." ] ;
    sh:property [ sh:path lime:entry ; sh:class ontolex:LexicalEntry ; sh:severity sh:Violation ;
        sh:message "Lexicon members must be lexical entries." ] ;
    sh:property [ sh:path lime:language ; sh:minCount 1 ; sh:maxCount 1 ; sh:severity sh:Violation ;
        sh:message "A lexicon must specify exactly one language." ] ;
    sh:property <LanguagePropertyShape>, <LexicalEntriesCountShape> ;
    sh:property [ sh:path lime:linguisticCatalog ; sh:nodeKind sh:BlankNodeOrIRI ; sh:severity sh:Violation ;
        sh:message "A linguistic catalogue must be an RDF resource." ] .

<LanguagePropertyShape> a sh:PropertyShape ;
    sh:path lime:language ;
    sh:or ( [ sh:datatype xsd:language ] [ sh:datatype xsd:string ] ) ;
    sh:severity sh:Violation ;
    sh:message "A language must be an xsd:language or xsd:string literal." .

<LexicalEntriesCountShape> a sh:PropertyShape ;
    sh:path lime:lexicalEntries ; sh:datatype xsd:integer ; sh:minInclusive 0 ;
    sh:severity sh:Violation ; sh:message "The number of lexical entries must be a non-negative integer." .

<LexicalEntryShape> sh:property <LanguagePropertyShape> ;
    sh:property [ sh:path lime:language ; sh:maxCount 1 ; sh:severity sh:Warning ;
        sh:message "A lexical entry should specify at most one language." ] .
<ConceptSetShape> sh:property <LanguagePropertyShape> .
```

### **7.2 Lexicalization Set**

For Sections 7.2–7.5, only the values that are present are checked, without imposing the formal cardinalities of the linked datasets. Explicit typing of external reference datasets is not required. Statistics are validated using shared shapes (Section 7.6).

```
<LexicalizationSetShape> a sh:NodeShape ;
    sh:targetClass lime:LexicalizationSet ;
    sh:property <ReferenceDatasetShape>, <LexiconDatasetShape>, <LanguagePropertyShape> ;
    sh:property [ sh:path lime:lexicalizationModel ; sh:nodeKind sh:BlankNodeOrIRI ; sh:severity sh:Violation ;
        sh:message "A lexicalization model must be an RDF resource." ] .

<ReferenceDatasetShape> a sh:PropertyShape ;
    sh:path lime:referenceDataset ; sh:nodeKind sh:BlankNodeOrIRI ; sh:severity sh:Violation ;
    sh:message "A reference dataset must be an RDF resource." .

<LexiconDatasetShape> a sh:PropertyShape ;
    sh:path lime:lexiconDataset ; sh:class lime:Lexicon ; sh:severity sh:Violation ;
    sh:message "A lexicon dataset must be a lexicon." .
```

### **7.3 Partitions**

Both types of partition are allowed, without requiring correspondence between the type of the parent dataset and that of the partition. For `resourceType`, only its nature as an RDF resource is checked, without requiring explicit typing as `rdfs:Class` (formal range). Cycles and completeness are not checked.

```
<PartitionPropertyShape> a sh:PropertyShape ;
    sh:path lime:partition ; sh:or ( [ sh:class lime:LexicalizationSet ] [ sh:class lime:LexicalLinkset ] ) ;
    sh:severity sh:Violation ; sh:message "A partition must be a lexicalization set or lexical linkset." .

<ResourceTypePropertyShape> a sh:PropertyShape ;
    sh:path lime:resourceType ; sh:nodeKind sh:BlankNodeOrIRI ; sh:severity sh:Violation ;
    sh:message "A resource type must be an RDF resource." .

<LexicalizationSetShape> sh:property <PartitionPropertyShape>, <ResourceTypePropertyShape> .
<LexicalLinksetShape> sh:property <PartitionPropertyShape>, <ResourceTypePropertyShape> .
```

### **7.4 Lexical Linkset**

The values of dataset links and statistics are checked, without requiring the presence of links or explicit typing as `void:Linkset`.

```
<LexicalLinksetShape> a sh:NodeShape ;
    sh:targetClass lime:LexicalLinkset ;
    sh:property <ReferenceDatasetShape>, <ConceptualDatasetShape> .

<ConceptualDatasetShape> a sh:PropertyShape ;
    sh:path lime:conceptualDataset ; sh:class ontolex:ConceptSet ; sh:severity sh:Violation ;
    sh:message "A conceptual dataset must be a concept set." .

<ConceptSetShape> sh:property [ sh:path lime:concepts ; sh:datatype xsd:integer ; sh:minInclusive 0 ;
    sh:severity sh:Violation ; sh:message "The number of concepts must be a non-negative integer." ] .
```

### **7.5 Conceptualization Set**

The constraints on linked datasets are reused, without mandatory cardinalities.

```
<ConceptualizationSetShape> a sh:NodeShape ;
    sh:targetClass lime:ConceptualizationSet ;
    sh:property <LexiconDatasetShape>, <ConceptualDatasetShape> .
```

### **7.6 Formal Definition of Properties**

Statistical properties are grouped according to their declared datatypes. Non-negativity is an additional requirement. Formulas, denominators, and correspondence with the actual data are not checked. Alternative paths make the shapes more compact, but the report may identify the path rather than the individual predicate.

```
<LexicalStatisticsShape> a sh:NodeShape ;
    sh:targetClass lime:LexicalizationSet, lime:LexicalLinkset, lime:ConceptualizationSet ;
    sh:property [ sh:path [ sh:alternativePath ( lime:lexicalEntries lime:references lime:lexicalizations lime:concepts lime:links lime:conceptualizations ) ] ;
        sh:datatype xsd:integer ; sh:minInclusive 0 ; sh:severity sh:Violation ;
        sh:message "Lexical statistics expressed as counts must be non-negative integers." ] ;
    sh:property [ sh:path [ sh:alternativePath ( lime:avgNumOfLexicalizations lime:avgNumOfLinks lime:percentage lime:avgAmbiguity lime:avgSynonymy ) ] ;
        sh:datatype xsd:decimal ; sh:minInclusive 0 ; sh:severity sh:Violation ;
        sh:message "Lexical statistics expressed as decimals must be non-negative decimals." ] .
```

### **7.7 Publication Scenarios**

No additional shapes are introduced: the publication scenarios motivate the decision not to impose metadata completeness or validate statistics against potentially partial graphs.

|Case|Expected Result|
|---|---|
|Lexicon without entries|Warning|
|Entry value of an incorrect type|Violation|
|Lexicon without a language or with multiple languages|Violation|
|Language represented as a string or `xsd:language`|Conforms with respect to the datatype|
|Entry without a language|No specific constraint|
|Entry with multiple languages|Warning|
|Negative statistic|Violation|
|Specialized dataset without metadata|No specific constraint|

The results are expected outcomes and have not been verified using a SHACL engine. The lime OWL file has not been independently verified.
## 8. Linguistic Description

*Esclusa dall’analisi sistematica.*

La sezione 8 delle linee guida, dedicata alla descrizione linguistica, non viene sottoposta a un’analisi sistematica nell’ambito del presente lavoro. A differenza delle sezioni precedenti, essa riguarda principalmente l’integrazione del modello OntoLex con vocabolari esterni per la rappresentazione delle informazioni linguistiche.

La definizione di vincoli relativi a tali vocabolari richiederebbe ulteriori considerazioni di carattere linguistico e metodologico, legate sia alle caratteristiche delle singole lingue sia alle scelte teoriche e descrittive adottate nella costruzione delle risorse lessicali.

Si ritiene pertanto preferibile demandare la validazione di tali informazioni a profili SHACL complementari, sviluppati in funzione dei vocabolari utilizzati e delle esigenze specifiche delle risorse da validare.

Rimane invariato il warning relativo a `lexinfo:partOfSpeech` introdotto nella sezione 3.1, in quanto motivato dalla discussione delle entrate lessicali nel modulo Core. Non vengono introdotte ulteriori shape nella sezione 8.

---

## Appendice A — Osservazioni critiche sulle shape derivate dal validatore OntoLex

*Documento di lavoro per la discussione tra coautori.*

### A.1 Premessa

Il file `ontolex-shapes (1).ttl` si presenta come una traduzione in SHACL del validatore Python `src/ontolex-validator.py`, con l'obiettivo dichiarato di conservare i codici diagnostici e i livelli di severità del programma originale. Le osservazioni seguenti riguardano il comportamento delle shape in rapporto alla specifica OntoLex, non la fedeltà della traduzione al programma Python, che non è stato esaminato. Si distinguono possibili errori tecnici, scelte di modellazione discutibili e differenze metodologiche. L'analisi è statica: i casi di prova proposti non sono ancora stati eseguiti.

### A.2 Possibili errori tecnici

#### A.2.1 Direzione di `isLexicalizedSenseOf` nel targeting

In `:LexicalSenseShape` compare il seguente ramo del target SPARQL:

```sparql
?s2 <http://www.w3.org/ns/lemon/ontolex#isLexicalizedSenseOf> ?this .
```

Il nodo oggetto di questa proprietà è un `ontolex:LexicalConcept`, non un `ontolex:LexicalSense`. Il filtro successivo richiede inoltre che il nodo abbia almeno una proprietà uscente appartenente ai namespace OntoLex considerati; tale filtro non risolve il problema di identificazione della classe.

Caso di prova:

```turtle
:s a ontolex:LexicalSense ; ontolex:isLexicalizedSenseOf :c .
:c a ontolex:LexicalConcept ; ontolex:lexicalizedSense :s .
```

Il concetto `:c` può essere selezionato come senso e ricevere erroneamente il messaggio `SENSE_NO_REF`. Anche il ramo relativo a `synsem:ontoMapping` e quello relativo all'oggetto di `vartrans:senseRel` meritano una verifica quando verranno analizzati i rispettivi moduli.

#### A.2.2 Proprietà numeriche trattate come testo con tag di lingua

`:LemonTextPropertyShape` applica `NO_LANG` e `BAD_LANG` non soltanto alle rappresentazioni di forme, ma anche a proprietà LIME quali `lime:lexicalEntries`, `lime:percentage` e `lime:avgAmbiguity`. Il filtro di `NO_LANG` è:

```sparql
FILTER ( isLiteral(?value) && LANG(?value) = "" )
```

Di conseguenza, un valore numerico come `lime:lexicalEntries 100` soddisfa la condizione di errore. Un tag di lingua non è appropriato per un valore numerico. Occorre distinguere i vincoli sui tipi di dato delle singole proprietà. La verifica sistematica dei codomini LIME è rinviata alla sezione 7.

#### A.2.3 Classificazione di `lime:referenceDataset`

La proprietà compare sia nell'elenco delle proprietà testuali sia nell'elenco utilizzato per `DP_INVALID_OBJ`. Un collegamento a un dataset mediante IRI verrebbe quindi rifiutato da quest'ultima regola. La classificazione come proprietà di dato è da verificare rispetto al modulo LIME; il relativo file OWL non è stato esaminato in questa fase.

#### A.2.4 Espressione regolare per i codici di lingua

Le regole `BAD_LANG` di `:LimeLanguageShape` e `:LemonTextPropertyShape` utilizzano una regex il cui segmento iniziale è `^(...?)`. Il punto indica un carattere generico, non una lettera, e il segmento ammette soltanto due o tre caratteri. Ad esempio, un identificatore come `12` può superare il controllo, mentre un tag costituito esclusivamente da subtags di uso privato come `x-example` viene escluso. Non si tratta dunque di un controllo completo della sintassi BCP 47. Inoltre, la correttezza sintattica e la registrazione dei subtags sono problemi distinti. Si propone di verificare la regola con una suite di esempi validi e non validi prima di riutilizzarla.

### A.3 Scelte di modellazione da discutere

| Regola | Osservazione |
|---|---|
| `ENTRY_NO_CAN_FORM` | Il warning presuppone che sia normalmente individuabile un lemma privilegiato. OntoLex ammette entrate senza forma canonica; il nostro profilo non segnala tale assenza. |
| `SENSE_NO_REF` | La violazione rispecchia la cardinalità minima formale, ma può risultare troppo severa per risorse lessicografiche prive di ontologia di riferimento. Nel nostro profilo è un warning. |
| `SENSE_MANY_REF` | Il warning è meno severo del nostro vincolo: più referenti distinti compromettono l'interpretazione del senso come reificazione di una coppia entrata–referente. |
| `BNODE` | Il warning riguarda ogni tripla con soggetto anonimo, salvo `rdf:first` e `rdf:rest`. Può quindi segnalare rappresentazioni legittime, ad esempio una descrizione anonima delle condizioni d'uso. Si tratta di una preferenza di pubblicazione, non di un errore intrinseco al modello. |
| `UNRECOGNIZED` | La lista dei namespace ammessi non include, ad esempio, SKOS, Dublin Core o LexInfo 3.0. Salvo l'eccezione per proprietà dichiarate `owl:AnnotationProperty`, il messaggio informativo può riguardare normali integrazioni tra vocabolari. |

### A.4 Differenze metodologiche e copertura

**Proprietà inverse.** `:LexicalSenseShape` conta soltanto i valori diretti di `ontolex:reference`. Un referente espresso esclusivamente mediante `ontolex:isReferenceOf` non soddisfa il minimo senza inferenza; inoltre, un secondo referente espresso nella direzione inversa non viene contato. Il nostro profilo utilizza percorsi alternativi e inversi. Non si propone di imporre la materializzazione delle inferenze.

**Cardinalità e codomini.** Nel modulo Core, il validatore non presenta vincoli dedicati per l'esistenza di almeno una forma per entrata, per l'associazione univoca tra senso ed entrata, o per l'appartenenza di almeno un concetto lessicale a un `ConceptSet`. Le verifiche generiche della natura dei nodi non sostituiscono necessariamente i controlli di appartenenza alle classi previste dai codomini. Si tratta di differenze di copertura, non necessariamente di errori rispetto agli obiettivi del validatore originale.

**Identificazione dei nodi da validare.** Il targeting basato sulle proprietà consente di individuare risorse prive di tipizzazione esplicita, costituendo un vantaggio rispetto al nostro approccio prevalentemente basato su `sh:targetClass`. Tuttavia, i rami SPARQL che utilizzano direttamente `rdf:type` non includono automaticamente tutte le istanze delle sottoclassi in assenza di inferenza; gli altri rami possono recuperare alcune di tali istanze. Occorre valutare congiuntamente copertura e falsi positivi, nonché il requisito di supporto dei target SPARQL da parte del motore di validazione.

**Inventari del vocabolario.** `NOT_LEMON_URI` è utile per individuare errori ortografici negli IRI OntoLex. L'inventario statico richiede però manutenzione e una precisa identificazione della versione del modello. Una possibile alternativa consiste nel generarlo a partire dai file OWL delle versioni considerate. Analogamente, le regole generiche `DP_INVALID_OBJ` e `OP_INVALID_OBJ` dipendono dalla correttezza della classificazione delle proprietà.

### A.5 Verifiche congiunte proposte

Si propone di confrontare i due profili su piccoli grafi RDF controllati, includendo almeno: un concetto erroneamente selezionabile come senso; metadati numerici LIME; riferimenti espressi mediante proprietà inverse; entrate senza lemma privilegiato; sensi privi di referente; risorse anonime legittime; istanze di sottoclassi e risorse non tipizzate. I codici diagnostici stabili del validatore costituiscono un elemento utile per il confronto dei risultati.

L'obiettivo non è stabilire a priori la superiorità di un insieme di shape, bensì distinguere gli errori effettivi dalle differenze tra profili di validazione e concordare con i coautori le eventuali modifiche. Per il momento le shape sviluppate nelle sezioni 3.1–3.6 restano invariate.
