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

#### Specifica formale e provenienza del vincolo

La proprietà `ontolex:usage` è definita come `owl:ObjectProperty`, con dominio `ontolex:LexicalSense` e codominio `rdfs:Resource`. Non sono previste restrizioni di cardinalità. Il vincolo deriva dalla specifica formale OWL e integra la shape già definita per i sensi lessicali.

#### Motivazione

La proprietà `ontolex:usage` permette di arricchire la rappresentazione di un senso lessicale mediante informazioni relative alle condizioni d’uso, al registro linguistico, alle connotazioni e alle sfumature di significato che non sono necessariamente rappresentate nell’ontologia di riferimento. Due entrate lessicali possono infatti riferirsi alla stessa entità ontologica pur presentando differenze significative dal punto di vista semantico o pragmatico.

Le linee guida non prescrivono una particolare modalità di rappresentazione delle condizioni d’uso. Queste possono essere descritte mediante espressioni in linguaggio naturale oppure attraverso risorse appartenenti a vocabolari controllati o ad altre ontologie.

Il vincolo SHACL proposto si limita pertanto a verificare che il valore della proprietà sia un IRI o un nodo anonimo, in conformità con la sua definizione come proprietà oggetto. Non vengono introdotti ulteriori vincoli relativi alla struttura interna, alla tipizzazione o alla cardinalità delle risorse associate.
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

#### Risultati attesi

| Caso | Esito rispetto al solo vincolo di questa sezione |
| --- | --- |
| Nessuna informazione relativa all’uso | Conforme |
| Una o più risorse associate | Conforme |
| Valore costituito da un IRI | Conforme |
| Valore costituito da un nodo anonimo | Conforme |
| Valore costituito da un letterale | Violazione |
| Risorsa priva di tipo esplicito | Conforme |
| Risorsa priva di `rdf:value` | Conforme |
| Descrizione testuale della risorsa priva di indicazione della lingua | Conforme |

#### Decisioni e limiti

Non si introducono vincoli autonomi sul dominio, né si impone l’utilizzo di un vocabolario specifico. La conformità al vincolo non garantisce la correttezza linguistica delle informazioni relative alle condizioni d’uso né la loro pertinenza rispetto al senso lessicale. La verifica di tali aspetti richiederebbe conoscenze linguistiche aggiuntive ed eventualmente vincoli specifici per i vocabolari utilizzati. Gli esempi illustrano esclusivamente il vincolo di questa sezione, non la conformità complessiva a `LexicalSenseShape`. I risultati sono attesi e non ancora verificati sperimentalmente.

### 3.6 Lexical Concept

#### Specifica e motivazione

La classe `ontolex:LexicalConcept` (sottoclasse di `skos:Concept` e `semiotics:Meaning`) permette di distinguere la rappresentazione del significato lessicale dal riferimento a un'entità ontologica. Tale distinzione risulta particolarmente rilevante nella lessicografia digitale e nella rappresentazione di risorse onomasiologiche, quali i wordnet.

| Proprietà | Dominio | Codominio |
| --- | --- | --- |
| `ontolex:evokes` | LexicalEntry | LexicalConcept |
| `ontolex:isEvokedBy` | LexicalConcept | LexicalEntry |
| `ontolex:lexicalizedSense` | LexicalConcept | LexicalSense |
| `ontolex:isLexicalizedSenseOf` | LexicalSense | LexicalConcept |
| `ontolex:concept` | Resource | LexicalConcept |
| `ontolex:isConceptOf` | LexicalConcept | Resource |

I vincoli verificano i codomini delle sei proprietà (provenienza: OWL; severità: `sh:Violation`). Non si richiede che ogni concetto lessicale sia associato a un'entrata, a un senso o a un referente ontologico. Si possono così rappresentare inventari concettuali indipendentemente dalle loro lessicalizzazioni, risorse in fase di costruzione e lacune lessicali.

Non si richiede la materializzazione della catena `ontolex:sense` / `ontolex:isLexicalizedSenseOf`, dalla quale si può inferire `ontolex:evokes`, né delle proprietà inverse. Il vincolo originale su `evokes` viene mantenuto, ma la severità passa da warning a violation.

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

#### ConceptSet: discrepanza nella specifica formale

L'assioma di equivalenza nella specifica OWL fornita è `skos:inScheme min 1 ontolex:LexicalConcept`. Tuttavia, la direzione della relazione illustrata negli esempi delle linee guida richiede l'inversa della proprietà: è il concetto ad appartenere allo schema, non viceversa. Le linee guida indicano inoltre `void:Dataset` come superclasse, assioma non presente nella definizione della classe nel file OWL fornito.

Si privilegia quindi l'interpretazione suggerita dalla descrizione in linguaggio naturale e dagli esempi RDF, anziché riprodurre letteralmente l'assioma OWL. Il vincolo corrisponde alla restrizione `inverse skos:inScheme min 1 ontolex:LexicalConcept`. L'utilizzo di `sh:inversePath` permette di individuare i concetti appartenenti all'insieme, mentre `sh:qualifiedMinCount` verifica che almeno uno sia un concetto lessicale senza escludere altri tipi di membri. Provenienza: interpretazione correttiva delle linee guida e dell'assioma OWL; severità: `sh:Violation`.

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

#### Esempi e risultati attesi

```turtle
:conceptLexicon a ontolex:ConceptSet .
:consumption1 a ontolex:LexicalConcept ;
    skos:inScheme :conceptLexicon .
```

Questo esempio soddisfa il vincolo di appartenenza. Un insieme privo di concetti lessicali genera invece una violazione.

| Caso | Risultato atteso |
| --- | --- |
| Concetto senza entrate, sensi o referenti | Conforme |
| Entrata che evoca più concetti | Conforme |
| Concetto lessicalizzato da più sensi | Conforme |
| Letterale come valore di `evokes` o `isConceptOf` | Violazione |
| Classe errata del valore di `lexicalizedSense` | Violazione |
| ConceptSet senza concetti lessicali | Violazione |
| ConceptSet con concetti lessicali e altri membri | Conforme |
| Concetto lessicale senza ConceptSet | Conforme |

#### Decisioni e limiti

Si mantiene il warning della sezione 3.4 per i sensi privi di referente ontologico anche quando sono associati a un concetto lessicale: le due relazioni non sono intercambiabili nella specifica OntoLex. Non si impongono definizioni SKOS, asserzioni esplicite delle superclassi o ulteriori vincoli sul dominio. La validazione generale di SKOS rimane fuori ambito. La discrepanza relativa a ConceptSet evidenzia come la definizione di vincoli possa contribuire all'individuazione di possibili incongruenze nella specifica ontologica. I risultati sono attesi, non ancora verificati mediante un motore SHACL.

## 4. Syntax and Semantics (synsem)

**Stato:** vincoli concordati; verifica sperimentale da effettuare.

Rispetto al modulo Core, per il modulo synsem si adotta un approccio meno restrittivo. Le strutture di rappresentazione sintattica e di corrispondenza tra sintassi e semantica rispondono a esigenze specialistiche, non necessariamente condivise da tutte le risorse lessicali. Si privilegia la correttezza strutturale delle informazioni effettivamente rappresentate, evitando requisiti di completezza descrittiva. Alcune caratteristiche formali, tra cui la funzionalità inversa, non vengono tradotte in vincoli. Le proposte si basano sulle linee guida; il file OWL specifico di synsem non è stato ancora verificato.

### 4.1 Syntactic Frames

Non si richiede la presenza di frame sintattici né un determinato numero di argomenti. Si verificano i codomini delle proprietà utilizzate. Non si impone la funzionalità inversa di `synsem:synBehavior`, per consentire il riutilizzo dei frame. Non si richiede la materializzazione di `synsem:synArg` quando si utilizzano sottoproprietà specializzate, né si tenta di enumerare tutte le sottoproprietà esterne.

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

La rappresentazione delle corrispondenze tra sintassi e semantica presuppone un livello di formalizzazione non necessariamente richiesto dagli obiettivi di una risorsa lessicale. Si verifica la correttezza strutturale delle corrispondenze eventualmente rappresentate, senza imporne la completezza. Il percorso alternativo comprende le sottoproprietà indicate senza richiedere inferenza. La cardinalità massima di `ontoMapping` viene trattata come warning; non si verifica la funzionalità inversa. Non si richiede un referente diretto per ogni mapping, anche perché la semantica può essere espressa mediante submapping.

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

### 4.3 Complex ontology mappings / submappings

Per `submap` si verifica il codominio, senza controllare cicli, completezza semantica o numero minimo di submapping. Per `optional` si verifica il tipo booleano. La presenza di più valori viene segnalata mediante warning come vincolo aggiuntivo di qualità dei dati: il conteggio riguarda i nodi RDF distinti e non necessariamente valori booleani semanticamente diversi.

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

Analogamente a `ontolex:usage`, si verifica la natura dei valori senza imporre una particolare formalizzazione delle condizioni. Non si richiede la tipizzazione come `owl:Class` e non si verifica la soddisfacibilità delle condizioni rispetto all'ontologia di riferimento.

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

#### Risultati attesi e limiti del modulo

| Situazione | Risultato atteso (solo synsem) |
| --- | --- |
| Entrata senza frame | Nessuna segnalazione |
| Frame senza argomenti espliciti | Nessuna segnalazione |
| Valore di synBehavior di classe incompatibile | Violation |
| Mapping senza referente diretto | Nessuna segnalazione |
| Mapping con più referenti | Violation |
| Più valori di ontoMapping | Warning |
| optional con valore non booleano | Violation |
| optional con true e false | Warning |
| Condizione rappresentata da un letterale | Violation |

I vincoli di codominio e tipo di nodo derivano dalla lettura delle specifiche nelle linee guida; il warning sulla cardinalità di `optional` è una scelta aggiuntiva del profilo. Non si introducono ulteriori vincoli sul dominio. I risultati sono attesi, non verificati mediante un motore SHACL. Occorre confrontare le direzioni, i codomini e le caratteristiche delle proprietà con il file OWL synsem prima di considerare definitivo il modulo.

## 5. Decomposition (decomp)

Per il modulo decomp si adotta un approccio minimale, limitando la validazione alla verifica dei codomini di `decomp:subterm` e `decomp:constituent` e della natura dei valori di `decomp:correspondsTo`.

### 5.1 Subterms

Si verifica che il valore di `decomp:subterm` sia un'entrata lessicale, senza imporre la presenza di una decomposizione o un numero minimo di sottotermini.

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

La shape relativa a `decomp:constituent` viene condivisa dalle entrate lessicali e dai componenti, consentendo la decomposizione ricorsiva. Per `decomp:correspondsTo` si escludono soltanto i valori letterali, alla luce della discrepanza discussa nella sezione 5.3.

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

### 5.3 Phrase structure

La discrepanza tra la definizione formale del codominio di `decomp:correspondsTo` nella sezione 5.2 delle linee guida e l'utilizzo di `synsem:SyntacticFrame` come valore nella sezione 5.3 suggerisce l'opportunità di adottare un vincolo meno restrittivo, che escluda soltanto l'utilizzo di valori letterali.

Non vengono introdotti vincoli relativi alla cardinalità, al dominio, all'ordinamento dei componenti, alla circolarità, al riutilizzo dei componenti o alla struttura complessiva della decomposizione, lasciando agli autori delle risorse lessicali la possibilità di rappresentare tali informazioni con diversi livelli di granularità. Non si introducono vincoli SHACL-SPARQL.

#### Risultati attesi e limiti

| Situazione | Risultato atteso (solo decomp) |
| --- | --- |
| Entrata senza decomposizione | Nessuna segnalazione |
| Sottotermine di classe incompatibile | Violation |
| Costituente di classe incompatibile | Violation |
| `correspondsTo` con valore letterale | Violation |
| `correspondsTo` con valore IRI o blank node | Nessuna segnalazione |
| Componenti senza ordinamento o corrispondenza esplicita | Nessuna segnalazione |

I risultati sono attesi, non verificati mediante un motore SHACL. Il file OWL decomp non è stato verificato separatamente.

## 6. Variation & Translation (vartrans)

Si adotta un profilo minimale, limitato alla correttezza strutturale delle relazioni e alla distinzione tra entrate, sensi e concetti lessicali. Tutti i vincoli sono espressi in SHACL Core con severità `sh:Violation`.

### 6.1 Lexico-Semantic Relations

Si verificano i codomini delle relazioni dirette e la natura binaria delle relazioni reificate. I percorsi alternativi comprendono le sottoproprietà esplicite del modulo senza richiedere inferenze. Non si impongono cardinalità separate per `source`, `target` o `category`, né la presenza di una categoria.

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

### 6.2 Translation

#### 6.2.1 Translation as shared reference

Non si introducono ulteriori vincoli rispetto al modulo Core. La condivisione di un riferimento non richiede una relazione di traduzione esplicita.

#### 6.2.2 Translation as a relation between lexical senses

I vincoli della sezione 6.1 includono già `vartrans:translation` e `vartrans:Translation`. Non si verifica che le entrate appartengano a lingue differenti, né si impone la condivisione di un riferimento ontologico.

#### 6.2.3 Translatable As

Si verifica esclusivamente il codominio, senza richiedere triple simmetriche esplicite o relazioni tra sensi.

```turtle
<LexicalEntryShape>
    sh:property [
        sh:path vartrans:translatableAs ;
        sh:class ontolex:LexicalEntry ;
        sh:severity sh:Violation ;
        sh:message "The target of translatableAs must be a lexical entry." ;
    ] .
```

#### 6.2.4 Translation Set

Si verifica il tipo delle traduzioni raggruppate, senza imporre cardinalità minime o informazioni di provenienza.

```turtle
<TranslationSetShape> a sh:NodeShape ;
    sh:targetClass vartrans:TranslationSet ;
    sh:property [
        sh:path vartrans:trans ;
        sh:class vartrans:Translation ;
        sh:severity sh:Violation ;
        sh:message "A translation set must contain translations." ;
    ] .
```

#### Risultati attesi e limiti

| Caso | Risultato atteso |
| --- | --- |
| Relazione reificata con due risorse distinte di tipo appropriato | Conforme |
| Relazione reificata con uno o tre estremi distinti | Violation |
| Traduzione tra sensi con lo stesso tag di lingua | Nessun vincolo specifico |
| Categoria letterale | Violation |
| Categoria assente o multipla | Nessun vincolo specifico |
| Insieme di traduzioni vuoto | Nessun vincolo specifico |

Non si introducono warning. I risultati sono attesi, non verificati mediante un motore SHACL. Il file OWL vartrans non è stato verificato separatamente.

## 7. Metadata (lime)

Prefissi utilizzati:

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix lime: <http://www.w3.org/ns/lemon/lime#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
```

### 7.1 Lexicon and Lexicon Metadata

Il lessico costituisce una struttura centrale del modello. Si distingue la correttezza dei valori dalla completezza del grafo: l'assenza di `lime:entry` genera un warning, poiché il grafo potrebbe contenere soltanto metadati; i valori presenti devono invece essere entrate lessicali. Si richiede esattamente un valore di `lime:language` per lessico (restrizione formale della sezione 7.1). Per le entrate la lingua è facoltativa; più valori generano un warning aggiuntivo.

Si ammettono `xsd:language` (codominio formale) e `xsd:string` (come negli esempi delle linee guida). La shape linguistica viene applicata anche a ConceptSet e LexicalizationSet, conformemente al dominio dichiarato. Non si richiede l'uso di identificatori esterni mediante Dublin Core, né la tipizzazione esplicita come `void:Dataset`. Il conteggio delle entrate, se presente, deve essere un intero non negativo; il limite inferiore è un requisito aggiuntivo motivato dalla natura del conteggio. Il catalogo linguistico deve essere una risorsa RDF.

Si rinvia la verifica della sintassi dei codici linguistici e della coerenza tra lingua del lessico, lingua delle entrate e tag delle forme: occorre considerare sottotag, traslitterazioni ed equivalenze tra codici ISO. Non si confronta il conteggio dichiarato con le triple osservate, che potrebbero rappresentare un'esportazione parziale.

```turtle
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

### 7.2 Lexicalization Set

Per le sezioni 7.2–7.5 si adottano esclusivamente controlli sui valori presenti, senza imporre le cardinalità formali dei dataset collegati. Non si richiede la tipizzazione dei dataset di riferimento esterni. Le statistiche sono validate mediante shape condivise (sezione 7.6).

```turtle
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

### 7.3 Partitions

Si ammettono entrambi i tipi di partizione, senza imporre la corrispondenza tra il tipo del dataset padre e quello della partizione. Per `resourceType` si verifica soltanto la natura di risorsa RDF, senza richiedere la tipizzazione esplicita come `rdfs:Class` (codominio formale). Non si controllano cicli o completezza.

```turtle
<PartitionPropertyShape> a sh:PropertyShape ;
    sh:path lime:partition ; sh:or ( [ sh:class lime:LexicalizationSet ] [ sh:class lime:LexicalLinkset ] ) ;
    sh:severity sh:Violation ; sh:message "A partition must be a lexicalization set or lexical linkset." .
<ResourceTypePropertyShape> a sh:PropertyShape ;
    sh:path lime:resourceType ; sh:nodeKind sh:BlankNodeOrIRI ; sh:severity sh:Violation ;
    sh:message "A resource type must be an RDF resource." .
<LexicalizationSetShape> sh:property <PartitionPropertyShape>, <ResourceTypePropertyShape> .
<LexicalLinksetShape> sh:property <PartitionPropertyShape>, <ResourceTypePropertyShape> .
```

### 7.4 Lexical Linkset

Si verificano i valori dei collegamenti ai dataset e delle statistiche, senza imporre la presenza dei collegamenti né la tipizzazione esplicita come `void:Linkset`.

```turtle
<LexicalLinksetShape> a sh:NodeShape ;
    sh:targetClass lime:LexicalLinkset ;
    sh:property <ReferenceDatasetShape>, <ConceptualDatasetShape> .
<ConceptualDatasetShape> a sh:PropertyShape ;
    sh:path lime:conceptualDataset ; sh:class ontolex:ConceptSet ; sh:severity sh:Violation ;
    sh:message "A conceptual dataset must be a concept set." .
<ConceptSetShape> sh:property [ sh:path lime:concepts ; sh:datatype xsd:integer ; sh:minInclusive 0 ;
    sh:severity sh:Violation ; sh:message "The number of concepts must be a non-negative integer." ] .
```

### 7.5 Conceptualization Set

Si riutilizzano i vincoli sui dataset collegati, senza cardinalità obbligatorie.

```turtle
<ConceptualizationSetShape> a sh:NodeShape ;
    sh:targetClass lime:ConceptualizationSet ;
    sh:property <LexiconDatasetShape>, <ConceptualDatasetShape> .
```

### 7.6 Formal definition of properties

Si raggruppano le proprietà statistiche secondo il tipo di dato dichiarato. La non negatività è un requisito aggiuntivo. Non si verificano le formule, i denominatori o la corrispondenza con i dati effettivi. I percorsi alternativi rendono le shape compatte, ma il report può identificare il percorso anziché il singolo predicato.

```turtle
<LexicalStatisticsShape> a sh:NodeShape ;
    sh:targetClass lime:LexicalizationSet, lime:LexicalLinkset, lime:ConceptualizationSet ;
    sh:property [ sh:path [ sh:alternativePath ( lime:lexicalEntries lime:references lime:lexicalizations lime:concepts lime:links lime:conceptualizations ) ] ;
        sh:datatype xsd:integer ; sh:minInclusive 0 ; sh:severity sh:Violation ;
        sh:message "Lexical statistics expressed as counts must be non-negative integers." ] ;
    sh:property [ sh:path [ sh:alternativePath ( lime:avgNumOfLexicalizations lime:avgNumOfLinks lime:percentage lime:avgAmbiguity lime:avgSynonymy ) ] ;
        sh:datatype xsd:decimal ; sh:minInclusive 0 ; sh:severity sh:Violation ;
        sh:message "Lexical statistics expressed as decimals must be non-negative decimals." ] .
```

### 7.7 Publication Scenarios

Non si introducono ulteriori shape: gli scenari di pubblicazione motivano la scelta di non imporre la completezza dei metadati e di non verificare statistiche rispetto a grafi potenzialmente parziali.

| Caso | Risultato atteso |
| --- | --- |
| Lessico senza entry | Warning |
| Valore entry di tipo errato | Violation |
| Lessico senza lingua o con più lingue | Violation |
| Lingua come stringa o xsd:language | Conforme rispetto al tipo |
| Entrata senza lingua | Nessun vincolo specifico |
| Entrata con più lingue | Warning |
| Statistica negativa | Violation |
| Dataset specializzato senza metadati | Nessun vincolo specifico |

I risultati sono attesi, non verificati mediante un motore SHACL. Il file OWL lime non è stato verificato separatamente.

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
