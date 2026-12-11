#  Critical Observations on the Shapes Derived from the OntoLex Validator

_Working document for discussion among co-authors._
## Contributors

- Fahad Khan, Consiglio Nazionale delle Ricerche - Istituto di Linguistica Computazionale 


### A.1 Introduction

The file `ontolex-shapes (1).ttl` appears to be a SHACL translation of the Python validator `src/ontolex-validator.py`, with the stated aim of preserving the diagnostic codes and severity levels of the original program. The following observations concern the behaviour of the shapes in relation to the OntoLex specification, rather than the fidelity of the translation to the Python program, which has not been examined. Potential technical errors, questionable modelling choices, and methodological differences are considered separately. The analysis is static: the proposed test cases have not yet been executed.

### A.2 Potential Technical Errors

#### A.2.1 Direction of `isLexicalizedSenseOf` in Targeting

In `:LexicalSenseShape`, the following branch of the SPARQL target appears:

```
?s2 <http://www.w3.org/ns/lemon/ontolex#isLexicalizedSenseOf> ?this .
```

The object node of this property is an `ontolex:LexicalConcept`, not an `ontolex:LexicalSense`. The subsequent filter also requires the node to have at least one outgoing property belonging to the considered OntoLex namespaces; however, this filter does not resolve the class identification problem.

Test case:

```
:s a ontolex:LexicalSense ; ontolex:isLexicalizedSenseOf :c .
:c a ontolex:LexicalConcept ; ontolex:lexicalizedSense :s .
```

The concept `:c` may be selected as a sense and incorrectly receive the `SENSE_NO_REF` message. The branch concerning `synsem:ontoMapping` and the one concerning the object of `vartrans:senseRel` also warrant verification when the corresponding modules are analysed.

#### A.2.2 Numeric Properties Treated as Text with Language Tags

`:LemonTextPropertyShape` applies `NO_LANG` and `BAD_LANG` not only to form representations but also to LIME properties such as `lime:lexicalEntries`, `lime:percentage`, and `lime:avgAmbiguity`. The `NO_LANG` filter is:

```
FILTER ( isLiteral(?value) && LANG(?value) = "" )
```

Consequently, a numeric value such as `lime:lexicalEntries 100` satisfies the error condition. A language tag is not appropriate for a numeric value. Constraints on the datatypes of individual properties must be distinguished. The systematic verification of LIME property ranges is deferred to Section 7.

#### A.2.3 Classification of `lime:referenceDataset`

The property appears both in the list of textual properties and in the list used for `DP_INVALID_OBJ`. A link to a dataset expressed through an IRI would therefore be rejected by the latter rule. Its classification as a datatype property must be verified against the LIME module; the corresponding OWL file has not been examined at this stage.

#### A.2.4 Regular Expression for Language Codes

The `BAD_LANG` rules of `:LimeLanguageShape` and `:LemonTextPropertyShape` use a regular expression whose initial segment is `^(...?)`. The dot represents any character, not a letter, and the segment allows only two or three characters. For example, an identifier such as `12` may pass the check, whereas a tag consisting exclusively of private-use subtags, such as `x-example`, is excluded. It is therefore not a complete check of BCP 47 syntax.

Furthermore, syntactic correctness and subtag registration are two distinct issues. It is proposed that the rule be tested against a suite of valid and invalid examples before being reused.

### A.3 Modelling Choices for Discussion

| Rule                | Observation                                                                                                                                                                                                                                                                              |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ENTRY_NO_CAN_FORM` | The warning presupposes that a privileged lemma can normally be identified. OntoLex allows entries without a canonical form; our profile does not flag this absence.                                                                                                                     |
| `SENSE_NO_REF`      | The violation reflects the formal minimum cardinality, but may be too severe for lexicographic resources without a reference ontology. In our profile, it is treated as a warning.                                                                                                       |
| `SENSE_MANY_REF`    | The warning is less severe than our constraint: multiple distinct referents compromise the interpretation of a sense as the reification of an entry–referent pair.                                                                                                                       |
| `BNODE`             | The warning concerns every triple with a blank node as its subject, except for `rdf:first` and `rdf:rest`. It may therefore flag legitimate representations, such as a blank-node description of usage conditions. This is a publication preference, not an error inherent to the model. |
| `UNRECOGNIZED`      | The list of permitted namespaces does not include, for example, SKOS, Dublin Core, or LexInfo 3.0. Apart from the exception for properties declared as `owl:AnnotationProperty`, the informational message may concern ordinary vocabulary integrations.                                 |

### A.4 Methodological Differences and Coverage

**Inverse properties.** `:LexicalSenseShape` counts only the direct values of `ontolex:reference`. A referent expressed exclusively through `ontolex:isReferenceOf` does not satisfy the minimum cardinality without inference; moreover, a second referent expressed in the inverse direction is not counted. Our profile uses alternative and inverse paths. We do not propose requiring the materialization of inferences.

**Cardinality and ranges.** In the Core module, the validator does not provide dedicated constraints for the existence of at least one form per entry, the unique association between a sense and a lexical entry, or the membership of at least one lexical concept in a `ConceptSet`. Generic checks on node kinds do not necessarily replace checks for membership in the classes specified by the property ranges. These are differences in coverage, not necessarily errors with respect to the objectives of the original validator.

**Identification of nodes to be validated.** Property-based targeting makes it possible to identify resources without explicit typing, representing an advantage over our predominantly `sh:targetClass`-based approach. However, SPARQL target branches that directly use `rdf:type` do not automatically include all subclass instances in the absence of inference; other branches may retrieve some of these instances. Coverage and false positives must be assessed jointly, together with the requirement that the validation engine support SPARQL targets.

**Vocabulary inventories.** `NOT_LEMON_URI` is useful for identifying spelling errors in OntoLex IRIs. However, a static inventory requires maintenance and precise identification of the model version. One possible alternative is to generate it from the OWL files of the versions under consideration. Similarly, the generic rules `DP_INVALID_OBJ` and `OP_INVALID_OBJ` depend on the correctness of the classification of properties.

### A.5 Proposed Joint Verification

It is proposed that the two profiles be compared using small, controlled RDF graphs, including at least: a concept that can be incorrectly selected as a sense; numeric LIME metadata; references expressed through inverse properties; entries without a privileged lemma; senses without a referent; legitimate blank nodes; subclass instances; and untyped resources. The validator's stable diagnostic codes provide a useful basis for comparing the results.

The objective is not to establish the superiority of one set of shapes over the other in advance, but rather to distinguish actual errors from differences between validation profiles and to agree with the co-authors on any necessary modifications. For the time being, the shapes developed in Sections 3.1–3.6 remain unchanged.