# Learning SHACL through OntoLex-lemon

*A practical introduction for Digital Humanities researchers*

This tutorial assumes that you can read basic RDF in Turtle and know what OntoLex lexical entries, forms and senses are. It assumes no previous knowledge of SHACL or Python programming. You will learn to read, write and experiment with shapes using examples adapted from the SHACL4OntoLex repository.

The examples are based on the consolidated shapes, not the earlier legacy validator. Shortened excerpts omit descriptive annotations or unrelated constraints for teaching purposes. They are not intended to replace the full validation profile.

## Contents

1. [Why SHACL?](#1-why-shacl)
2. [Your first experiment](#2-your-first-experiment)
3. [Targets and focus nodes](#3-targets-and-focus-nodes)
4. [Cardinality](#4-cardinality)
5. [Classes and node kinds](#5-classes-and-node-kinds)
6. [Datatypes and language tags](#6-datatypes-and-language-tags)
7. [Alternative paths](#7-alternative-paths)
8. [Inverse paths](#8-inverse-paths)
9. [Logical alternatives](#9-logical-alternatives)
10. [Qualified cardinality](#10-qualified-cardinality)
11. [Numerical constraints](#11-numerical-constraints)
12. [Severity and messages](#12-severity-and-messages)
13. [Reusable property shapes](#13-reusable-property-shapes)
14. [Reading reports](#14-reading-reports)
15. [SHACL and OWL](#15-shacl-and-owl)
16. [Exercises and solutions](#16-exercises-and-solutions)
17. [From examples to research](#17-from-examples-to-research)

## 1. Why SHACL?

Imagine that you have converted a historical dictionary to OntoLex. You want to check whether every lexical entry has a form, whether every written representation has a language tag, and whether every lexical sense is connected to its entry. Reading thousands of triples manually would be impractical.

SHACL (Shapes Constraint Language) lets you express these expectations as RDF and check them automatically. A *shape* is a description of conditions that selected RDF nodes should satisfy. A *constraint* is one particular condition within a shape.

There are two graphs involved:

| Graph | What it contains |
|---|---|
| Data graph | The dictionary or other resource being checked |
| Shapes graph | The rules against which it is checked |

The validator produces a third graph: the validation report. It does not repair or rewrite your dictionary. Think of a shape as an explicit editorial policy that a machine can check, rather than a new definition of what a word or sense is.

SHACL4OntoLex is a research validation profile, not an official OntoLex standard. Some constraints reflect formal ontology requirements, others reflect guidelines or practical recommendations. The distinction matters when interpreting results.

## 2. Your first experiment

Use the installation instructions in the repository README or quick-start tutorial. Open a terminal in the repository root with the Python environment activated. Create a folder called `learning` and use a plain text editor to create two files inside it. Save them as UTF-8, with the `.ttl` extension (not `.ttl.txt`).

### The data: `learning/data.ttl`

```turtle
@prefix : <https://example.org/dictionary/> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .

:cat a ontolex:LexicalEntry ;
    ontolex:canonicalForm :catForm .
:catForm a ontolex:Form ;
    ontolex:writtenRep "cat"@en .
```

### The rule: `learning/shapes.ttl`

```turtle
@prefix : <https://example.org/learning-shapes/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .

:FormShape a sh:NodeShape ;
    sh:targetClass ontolex:Form ;
    sh:property [
        sh:path ontolex:writtenRep ;
        sh:minCount 1 ;
        sh:datatype rdf:langString
    ] .
```

This is a shortened version of the repository's `FormShape` written-representation constraint.

Run:

```bash
pyshacl -s learning/shapes.ttl -i none -f human learning/data.ttl
```

Here `-s` selects the shapes, `-i none` disables additional inference and `-f human` requests readable output. Expect `Conforms: True`.

Now replace `"cat"@en` with `"cat"` in the data file and repeat. Expect `Conforms: False` and a datatype violation. Restore the original afterwards.

You can also use the project reporting script with your own shapes:

```bash
python scripts/validate_dataset.py learning/data.ttl --shapes learning/shapes.ttl
```

This produces CSV, text and RDF reports. For learning, the short pySHACL command is usually sufficient. Keep your experimental shapes separate from the repository's production shapes.

### Prefixes for later examples

The following examples are fragments. For each experiment, replace the contents of the relevant file with the appropriate prefixes and example triples. You may copy this complete prefix block into both files:

```turtle
@prefix : <https://example.org/learning/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix synsem: <http://www.w3.org/ns/lemon/synsem#> .
@prefix decomp: <http://www.w3.org/ns/lemon/decomp#> .
@prefix vartrans: <http://www.w3.org/ns/lemon/vartrans#> .
@prefix lime: <http://www.w3.org/ns/lemon/lime#> .
@prefix lexinfo: <http://www.lexinfo.net/ontology/3.0/lexinfo#> .
```

Unless stated otherwise, expected results below concern only the illustrated shape, not the complete repository profile. Small examples intentionally omit information checked by other shapes.

## 3. Targets and focus nodes

Read the first shape line by line:

| Expression | Meaning |
|---|---|
| `:FormShape a sh:NodeShape` | Give a name to a shape describing nodes |
| `sh:targetClass ontolex:Form` | Select instances of Form as focus nodes |
| `sh:property [...]` | Apply a property shape to each focus node |
| `sh:path ontolex:writtenRep` | Follow this property to find its value nodes |
| `sh:minCount 1` | Require at least one value node |
| `sh:datatype rdf:langString` | Check the datatype of every value node |

In the first experiment, `:catForm` is the focus node and `"cat"@en` is a value node. `:cat` is not a focus node of this shape.

A target is not a constraint: it selects what to check. If there are no targeted nodes, this shape produces no violations. An empty graph can therefore conform to many shapes. SHACL class targets also recognise subclass membership through subclass triples available to the validator, even without additional inference.

The repository also uses property-based targets. Here is its label recommendation, shortened:

```turtle
:CanonicalFormLabelShape a sh:NodeShape ;
    sh:targetSubjectsOf ontolex:canonicalForm ;
    sh:property [
        sh:path rdfs:label ;
        sh:minCount 1 ;
        sh:severity sh:Warning
    ] .
```

This selects subjects of `ontolex:canonicalForm`, whether or not they are explicitly typed as lexical entries. Our original cat data would generate one warning. Adding `rdfs:label "cat"@en` to the entry removes it. Notice that the shape does not check the datatype or language of the label.

Other SHACL Core targets include `sh:targetNode` (a specified node) and `sh:targetObjectsOf` (objects of a property). They are useful tools, but are not needed for this example.

## 4. Cardinality

Cardinality means the number of distinct RDF values reached by a path. The repository allows at most one canonical form:

```turtle
:LexicalEntryShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property [
        sh:path ontolex:canonicalForm ;
        sh:maxCount 1
    ] .
```

Try these data fragments separately:

```turtle
:entry a ontolex:LexicalEntry ;
    ontolex:canonicalForm :form1, :form2 .
```

This fails: two distinct values. Remove `:form2` and it passes. Remove the canonicalForm statement altogether and it still passes this particular shape. A maximum does not imply a minimum.

| Constraint | Permitted number of values |
|---|---|
| `sh:minCount 1` | One or more |
| `sh:maxCount 1` | Zero or one |
| Both together | Exactly one |
| Neither | No cardinality restriction |

This distinction is linguistically important: the project does not require every entry to have a privileged lemma. It requires a lexical form, which may be represented in several ways (Section 7).

RDF graphs are sets of triples. Repeating an identical triple does not create a second value. Two different IRIs, however, are distinct RDF terms for counting purposes, even if a human regards them as equivalent.

## 5. Classes and node kinds

The actual canonical-form property shape combines three checks:

```turtle
:LexicalEntryShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property [
        sh:path ontolex:canonicalForm ;
        sh:class ontolex:Form ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:maxCount 1 ;
        sh:severity sh:Violation
    ] .
```

`sh:class` asks whether each value is an instance of the required class, including subclasses known in the graph. `sh:nodeKind` checks the kind of RDF term.

```turtle
:entry a ontolex:LexicalEntry ;
    ontolex:canonicalForm :form .
:form a ontolex:Form .
```

This passes the illustrated shape. Removing the type assertion for `:form` makes the class check fail (assuming no other evidence of its class). Replacing `:form` with `"cat"` fails both the class and node-kind checks. A blank node typed as a Form passes:

```turtle
:entry a ontolex:LexicalEntry ;
    ontolex:canonicalForm [ a ontolex:Form ] .
```

The full profile also checks that the form has a written representation; this isolated shape does not.

Common node kinds are `sh:IRI`, `sh:BlankNode`, `sh:Literal` and `sh:BlankNodeOrIRI`. The last is used in the repository for `ontolex:denotes`, `ontolex:usage` and several other relationships where the value should be a resource but need not belong to a prescribed class.

## 6. Datatypes and language tags

Return to the first `FormShape`. The datatype constraint distinguishes a language-tagged string from an ordinary string.

| Written representation | Result |
|---|---|
| `"cat"@en` | Pass |
| `"gatto"@it` | Pass |
| `"mačka"@sr-Latn` | Pass |
| `"cat"` | Datatype violation |
| `42` | Datatype violation |
| `:cat` | Datatype violation |
| No writtenRep statement | Minimum-count violation |

Multiple language-tagged representations are allowed by this shape. It does not determine whether the language tag is linguistically correct, whether the spelling is accurate, or whether the representation agrees with the lexicon language.

The full repository also checks the datatype of `ontolex:phoneticRep` and `ontolex:representation` when present. Neither substitutes for the required `ontolex:writtenRep` in this profile. A phonetic representation alone therefore does not satisfy the written-representation requirement.

## 7. Alternative paths

The repository does not require the generic `ontolex:lexicalForm` triple to be explicitly repeated when a more specific property is used. It checks all three paths together:

```turtle
:LexicalEntryShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property [
        sh:path [ sh:alternativePath (
            ontolex:lexicalForm
            ontolex:canonicalForm
            ontolex:otherForm
        ) ] ;
        sh:class ontolex:Form ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:minCount 1
    ] .
```

The parentheses are Turtle syntax for an RDF list. The square brackets describe an anonymous path node. Read the path as `lexicalForm OR canonicalForm OR otherForm`.

```turtle
:entry a ontolex:LexicalEntry ;
    ontolex:otherForm :form .
:form a ontolex:Form .
```

This passes. Replace `otherForm` with either of the other properties and it still passes. Remove the relationship and it fails the minimum count. If the same form is linked by two of these properties, it is counted once. All reached values must satisfy the class and node-kind constraints.

The separate canonical-form maximum in Section 4 remains necessary: the alternative path does not limit the number of canonical forms. Combining constraints is how we express the intended policy without demanding redundant triples.

## 8. Inverse paths

A sense may be connected to its entry in either direction. The repository uses this shortened shape:

```turtle
:LexicalSenseShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalSense ;
    sh:property [
        sh:path [ sh:alternativePath (
            ontolex:isSenseOf
            [ sh:inversePath ontolex:sense ]
        ) ] ;
        sh:class ontolex:LexicalEntry ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:minCount 1 ;
        sh:maxCount 1
    ] .
```

An inverse path follows a property backwards, from object to subject. It does not insert an inverse triple into the data graph.

```turtle
:entry a ontolex:LexicalEntry ;
    ontolex:sense :sense .
:sense a ontolex:LexicalSense .
```

This passes. Alternatively, remove the `ontolex:sense` statement and add `:sense ontolex:isSenseOf :entry .` Both representations pass; using both also passes because they reach the same entry. Adding a second distinct associated entry fails the maximum count. Removing both relationships fails the minimum count.

This is a practical example of accommodating different RDF serialisations of equivalent linguistic information without requiring OWL inverse-property reasoning.

## 9. Logical alternatives

Sometimes more than one type of value is legitimate. The repository permits the values of `ontolex:isReferenceOf` to be either lexical senses or ontology mappings:

```turtle
:IsReferenceOfShape a sh:NodeShape ;
    sh:targetSubjectsOf ontolex:isReferenceOf ;
    sh:property [
        sh:path ontolex:isReferenceOf ;
        sh:nodeKind sh:BlankNodeOrIRI ;
        sh:or (
            [ sh:class ontolex:LexicalSense ]
            [ sh:class synsem:OntoMap ]
        )
    ] .
```

```turtle
:referent ontolex:isReferenceOf :mapping .
:mapping a synsem:OntoMap .
```

This passes. Typing the mapping as a lexical sense instead also passes. Typing it only as a Form fails the logical alternative. Each value must satisfy at least one branch; different values can satisfy different branches. The `sh:or` here is about conditions on values, not about which properties to follow (that is `sh:alternativePath`).

Other logical components include `sh:and`, `sh:not` and `sh:xone` (exactly one branch must conform). They are not interchangeable with cardinality constraints.

A second repository example is LIME language metadata: `sh:or ( [ sh:datatype xsd:language ] [ sh:datatype xsd:string ] )`. This permits both `"en"^^xsd:language` and `"en"`, but not `"en"@en`. It does not independently validate the syntax of every plain-string language code.

## 10. Qualified cardinality

A concept set should contain at least one lexical concept. Counting all SKOS members would not establish this, because some members might be generic SKOS concepts.

```turtle
:ConceptSetShape a sh:NodeShape ;
    sh:targetClass ontolex:ConceptSet ;
    sh:property [
        sh:path [ sh:inversePath skos:inScheme ] ;
        sh:qualifiedValueShape [ sh:class ontolex:LexicalConcept ] ;
        sh:qualifiedMinCount 1
    ] .
```

This is adapted from the repository. First find resources pointing to the set through `skos:inScheme`; then count only those satisfying the nested class shape.

```turtle
:set a ontolex:ConceptSet .
:concept a ontolex:LexicalConcept ;
    skos:inScheme :set .
:other a skos:Concept ;
    skos:inScheme :set .
```

This passes. Remove `:concept` and its statements, leaving only the generic SKOS member, and it fails. Unlike an ordinary `sh:class` constraint on the path, the qualified count does not demand that every member be a lexical concept. It demands that at least one be a lexical concept.

The choice of this membership direction is intentional in the project; see the detailed constraint rationale for discussion of the ontology restriction and the guidelines.

## 11. Numerical constraints

LIME metadata provides an example of combining datatype and numerical bounds:

```turtle
:LexiconShape a sh:NodeShape ;
    sh:targetClass lime:Lexicon ;
    sh:property [
        sh:path lime:lexicalEntries ;
        sh:datatype xsd:integer ;
        sh:minInclusive 0
    ] .
```

This is an inline adaptation of the repository's named `LexicalEntriesCountShape`.

```turtle
:lexicon a lime:Lexicon ;
    lime:lexicalEntries 100 .
```

Try replacing `100` with `0`, `-1`, `1.5`, and `"100"` in turn. Zero passes; a negative integer fails the bound; a positive decimal fails the exact datatype requirement. A string fails the datatype requirement and can also fail the numerical comparison. In the project's pySHACL tests the string produces two violations.

No value is required by this isolated shape. Nor does it check that the stated count equals the actual number of entries. That would be a different validation requirement. The repository uses similar checks for decimal statistics, without automatically recalculating them.

## 12. Severity and messages

SHACL supports `sh:Violation` (the default), `sh:Warning` and `sh:Info`. The project distinguishes mandatory constraints from recommendations. Consider the repository's reference-existence check:

```turtle
:LexicalSenseShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalSense ;
    sh:property [
        sh:path [ sh:alternativePath (
            ontolex:reference
            [ sh:inversePath ontolex:isReferenceOf ]
        ) ] ;
        sh:minCount 1 ;
        sh:severity sh:Warning ;
        sh:message "No ontological reference has been specified for this lexical sense."
    ] .
```

The message is shortened from the repository. A sense with no reference generates a warning, not a violation. Traditional dictionaries often supply definitions without linking meanings to an external ontology. This is a deliberate modelling decision, not a claim that the formal OntoLex reference requirement has disappeared.

The full profile uses a separate property shape with the same path for the maximum count of one and resource node kind; those checks have violation severity. Separate property shapes let us assign different severities to different conditions on the same path.

Under standard SHACL behaviour a warning still makes the report non-conforming. Our script uses that behaviour. A report with zero violations and warnings is therefore different from a report with zero violations but several warnings. Some validators offer options to tolerate warnings; always document such options when comparing experiments.

`sh:name` and `sh:description` can document a shape. `sh:message` supplies text for validation results. These annotations do not themselves enforce constraints.

## 13. Reusable property shapes

So far we have mostly written property shapes inside square brackets. They can also be named and shared. The repository's Decomp module uses this pattern (messages omitted):

```turtle
:ConstituentPropertyShape a sh:PropertyShape ;
    sh:path decomp:constituent ;
    sh:class decomp:Component ;
    sh:severity sh:Violation .

:LexicalEntryShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property :ConstituentPropertyShape .

:ComponentShape a sh:NodeShape ;
    sh:targetClass decomp:Component ;
    sh:property :ConstituentPropertyShape .
```

```turtle
:entry a ontolex:LexicalEntry ;
    decomp:constituent :component .
:component a decomp:Component ;
    decomp:constituent :nested .
:nested a decomp:Component .
```

Both relationships pass. Removing the type of `:nested` makes the nested relationship fail. Neither entry nor component is required to have constituents by this shape. Named property shapes make reuse and report interpretation easier. The full repository also shares property shapes for LIME language and dataset metadata.

## 14. Reading reports

A typical human-readable report for the first experiment contains information like this (illustrative, not a verbatim execution log):

```text
Conforms: False
Constraint Violation in DatatypeConstraintComponent:
    Severity: sh:Violation
    Focus Node: :catForm
    Value Node: Literal("cat")
    Result Path: ontolex:writtenRep
```

The focus node tells you where validation began; the value node tells you which value was problematic, if applicable. A missing-value result may have no value node at all. The result path tells you which relationship was examined. The source shape identifies the rule, and the constraint component identifies the type of failed check.

To obtain an RDF report:

```bash
pyshacl -s learning/shapes.ttl -i none -f turtle -o learning/report.ttl learning/data.ttl
```

The report is itself RDF. Important predicates include `sh:conforms`, `sh:result`, `sh:focusNode`, `sh:value`, `sh:resultPath`, `sh:sourceShape`, `sh:sourceConstraintComponent`, `sh:resultSeverity` and `sh:resultMessage`.

The project script also creates `results.csv` (individual results), `summary.csv` (grouped results) and `metadata.json` (configuration, checksums and statistics). Anonymous shapes and complex paths may appear as blank-node identifiers in CSV; use the text or RDF report and the shapes file to interpret them. Do not equate the number of results with the number of incorrect dictionary entries: one value can fail several constraints.

## 15. SHACL and OWL

OWL describes the meaning of vocabulary terms and supports inference. SHACL checks whether a graph meets specified requirements. They are complementary.

For example, an OWL range axiom may allow a reasoner to infer that a canonical form is an instance of `ontolex:Form`. In the absence of that inference or other class evidence, our `sh:class ontolex:Form` constraint may report a violation. An OWL existential restriction can be satisfied by an unspecified individual under open-world semantics, whereas a SHACL minimum count checks values actually reachable in the validation graph.

This does not mean that SHACL assumes everything absent is false in the world. It evaluates a particular graph against a particular profile. A missing statement may be an encoding omission, a consequence of how the graph was extracted, or an intentional modelling choice.

Our default is `inference=none`. Explicit subclass triples can still matter to SHACL class checks. Alternative and inverse paths accommodate selected modelling alternatives without materialising triples. The project does not systematically enforce all OWL property domains or all ontology axioms.

SHACL Core supplies the constraints used in this tutorial. SHACL-SPARQL permits more specialised checks using queries, but introduces additional complexity. Start with Core wherever it can express the intended requirement clearly.

## 16. Exercises and solutions

Use separate small data and shapes files, the prefix block in Section 2, and the same validation command. Predict the result before running it. The solutions concern isolated teaching shapes unless otherwise specified.

### Exercise A: optional versus obligatory information

Write a shape targeting lexical entries that permits at most one `lexinfo:partOfSpeech`, but does not require one. Make the result a warning. Try no value, one value and two distinct values.

**Solution** (adapted from the repository):

```turtle
:POSShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property [
        sh:path lexinfo:partOfSpeech ;
        sh:maxCount 1 ;
        sh:severity sh:Warning
    ] .
```

Zero and one value pass; two generate one warning. This shape does not validate the POS vocabulary or decide which classification is correct.

### Exercise B: a syntactic argument

Write a shape checking that `synsem:optional` on a `synsem:SyntacticArgument` is a boolean, if present. Try `true`, `"true"` and no value.

**Solution:**

```turtle
:ArgumentShape a sh:NodeShape ;
    sh:targetClass synsem:SyntacticArgument ;
    sh:property [
        sh:path synsem:optional ;
        sh:datatype xsd:boolean
    ] .
```

The bare Turtle boolean passes; the string fails; absence passes. The full repository additionally warns about more than one optionality value.

### Exercise C: a reified translation

Use the following shape, adapted from the repository's specialised sense-relation and generic relation shapes, combined here for teaching. Predict what happens if both endpoints are the same sense, if one endpoint is a lexical entry, or if you add a third distinct sense.

```turtle
:TranslationShape a sh:NodeShape ;
    sh:targetClass vartrans:Translation ;
    sh:property [
        sh:path [ sh:alternativePath (
            vartrans:relates vartrans:source vartrans:target
        ) ] ;
        sh:minCount 2 ;
        sh:maxCount 2 ;
        sh:class ontolex:LexicalSense
    ] .
```

```turtle
:translation a vartrans:Translation ;
    vartrans:source :sense1 ;
    vartrans:target :sense2 .
:sense1 a ontolex:LexicalSense .
:sense2 a ontolex:LexicalSense .
```

**Solution:** the original passes. Identical endpoints fail the minimum count; an entry endpoint fails the class check; three distinct sense endpoints fail the maximum count. The path does not independently require one source and one target. The full repository deliberately permits alternative representations and applies generic and specialised shapes separately.

### Exercise D: the full profile

Run the repository demonstration:

```bash
python scripts/validate_dataset.py datasets/example.ttl
```

Predict the results: the supplied example has an untagged written representation and a sense without a reference. Expect one violation and one warning. Inspect the reports. Copy the dataset into `learning/` before editing it. Add the language tag and a meaningful reference (for this artificial example, an example IRI is sufficient), then validate the copy. Do not add artificial references to real dictionaries merely to silence warnings.

## 17. From examples to research

Open `shapes/ontolex-shapes.ttl` and locate the shapes discussed above. The repository uses a base IRI and names such as `<LexicalEntryShape>`; the tutorial uses a local `:` prefix for readability. Several blocks extend the same named shape with additional properties. In RDF these blocks describe the same resource, not separate rules that overwrite one another.

Read `docs/SHACL4OntoLex.md` to understand why each requirement was selected. The automated tests in `tests/` provide further positive and negative examples. Run `python -m pytest -q` if you want to check the existing regression suite; you do not need to understand Python to inspect the embedded Turtle examples.

A preliminary CHAMUçA experiment reported zero violations and 233 warnings: 127 concerning missing sense references and 106 concerning missing labels. These results illustrate the distinction between mandatory checks and recommendations, not proof of complete linguistic quality. The dataset size and language were not confirmed in the reported experiment. Systematic constraint coverage analysis and independent dataset evaluation remain outstanding.

When designing your own shape, ask: What linguistic requirement am I expressing? Which nodes should be checked? Which alternative representations should be accepted? Is missing information a violation or a recommendation? Can I construct a positive and a negative example? Document the answers before applying the shape to a large resource.

### Further reading

- [W3C SHACL Recommendation](https://www.w3.org/TR/shacl/), especially the sections on targets, property paths, constraint components and validation reports.
- [OntoLex-lemon Community Report](https://www.w3.org/2016/05/ontolex/).
- [SHACL4OntoLex repository](https://github.com/anasfkhan81/SHACL4OntoLex).
- [pySHACL documentation](https://github.com/RDFLib/pySHACL).

### About this tutorial

Examples were checked against the available consolidated `ontolex-shapes-v1.ttl` snapshot, corresponding to the new repository shapes rather than the legacy file. They have been shortened or adapted as explicitly indicated. Expected outcomes are reasoned from the constraints; the individual tutorial experiments have not been independently executed. The repository's reported passing test suite and demonstration are separate evidence.
