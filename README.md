# SHACL4OntoLex

## Table of contents

**Quick start:** [Installation](#6-getting-started) · [Run the validator](#76-using-the-research-validation-script-recommended) · [Run the tests](#104-running-all-the-tests) · [New contributor tasks](#19-suggested-starting-tasks-for-new-contributors)

- [1. Introduction](#1-introduction)
- [2. Background: RDF, OWL, OntoLex and SHACL](#2-background-rdf-owl-ontolex-and-shacl)
  - [2.1 RDF](#21-rdf)
  - [2.2 OntoLex-lemon](#22-ontolex-lemon)
  - [2.3 OWL and automated reasoning](#23-owl-and-automated-reasoning)
  - [2.4 SHACL](#24-shacl)
- [3. Our approach to validation](#3-our-approach-to-validation)
  - [3.1 Sources of constraints](#31-sources-of-constraints)
  - [3.2 General design principles](#32-general-design-principles)
  - [3.3 Errors and warnings](#33-errors-and-warnings)
  - [3.4 Validation without inference](#34-validation-without-inference)
  - [3.5 Property domains](#35-property-domains)
- [4. Scope of the current shapes](#4-scope-of-the-current-shapes)
  - [4.1 OntoLex Core](#41-ontolex-core)
  - [4.2 Synsem](#42-synsem)
  - [4.3 Decomp](#43-decomp)
  - [4.4 Vartrans](#44-vartrans)
  - [4.5 LIME](#45-lime)
  - [4.6 Linguistic descriptions and exclusions](#46-linguistic-descriptions-and-exclusions)
- [5. Repository structure](#5-repository-structure)
  - [Important files](#important-files)
- [6. Getting started](#6-getting-started)
  - [6.1 Required software](#61-required-software)
  - [6.2 Opening a terminal](#62-opening-a-terminal)
  - [6.3 Downloading the repository](#63-downloading-the-repository)
  - [6.4 Creating a Python virtual environment](#64-creating-a-python-virtual-environment)
  - [6.5 Activating the virtual environment](#65-activating-the-virtual-environment)
  - [6.6 Installing the required packages](#66-installing-the-required-packages)
- [7. Validating an OntoLex dataset](#7-validating-an-ontolex-dataset)
  - [7.1 Creating a small example dataset](#71-creating-a-small-example-dataset)
  - [7.2 Running SHACL validation](#72-running-shacl-validation)
  - [7.3 Introducing a deliberate error](#73-introducing-a-deliberate-error)
  - [7.4 Validating another dataset](#74-validating-another-dataset)
  - [7.5 Saving validation reports](#75-saving-validation-reports)
  - [7.6 Using the research validation script (recommended)](#76-using-the-research-validation-script-recommended)
  - [7.7 Validating your own datasets](#77-validating-your-own-datasets)
  - [7.8 Output files and how to use them](#78-output-files-and-how-to-use-them)
  - [7.9 Optional validation settings](#79-optional-validation-settings)
  - [7.10 Reproducibility and responsible data handling](#710-reproducibility-and-responsible-data-handling)
- [8. Understanding a validation report](#8-understanding-a-validation-report)
  - [8.1 Multiple violations for a single value](#81-multiple-violations-for-a-single-value)
  - [8.2 Interpreting warnings](#82-interpreting-warnings)
- [9. Understanding the SHACL shapes](#9-understanding-the-shacl-shapes)
  - [9.1 Frequently used constraint components](#91-frequently-used-constraint-components)
  - [9.2 Alternative property paths](#92-alternative-property-paths)
- [10. The automated test suite](#10-the-automated-test-suite)
  - [10.1 Why automated testing is important](#101-why-automated-testing-is-important)
  - [10.2 Positive and negative tests](#102-positive-and-negative-tests)
  - [10.3 Organisation of the tests](#103-organisation-of-the-tests)
  - [10.4 Running all the tests](#104-running-all-the-tests)
  - [10.5 Running tests for an individual module](#105-running-tests-for-an-individual-module)
  - [10.6 Running an individual test](#106-running-an-individual-test)
  - [10.7 Investigating failed tests](#107-investigating-failed-tests)
- [11. How the tests are implemented](#11-how-the-tests-are-implemented)
  - [11.1 Test cases](#111-test-cases)
  - [11.2 Shared RDF examples](#112-shared-rdf-examples)
  - [11.3 Parametrised tests](#113-parametrised-tests)
  - [11.4 Validation procedure](#114-validation-procedure)
  - [11.5 Passing a negative test](#115-passing-a-negative-test)
- [12. Preliminary structural checks](#12-preliminary-structural-checks)
  - [File existence](#file-existence)
  - [Turtle syntax](#turtle-syntax)
  - [Meta-SHACL validation](#meta-shacl-validation)
- [13. Automated testing on GitHub](#13-automated-testing-on-github)
- [14. Current development status](#14-current-development-status)
- [15. Next research task: constraint coverage audit](#15-next-research-task-constraint-coverage-audit)
  - [15.1 Why coverage matters](#151-why-coverage-matters)
  - [15.2 Proposed audit methodology](#152-proposed-audit-methodology)
  - [15.3 Proposed audit outputs](#153-proposed-audit-outputs)
  - [15.4 Limitations of automated coverage measurement](#154-limitations-of-automated-coverage-measurement)
- [16. Future research task: evaluation using real-world datasets](#16-future-research-task-evaluation-using-real-world-datasets)
  - [16.1 Selecting datasets](#161-selecting-datasets)
  - [16.2 Recording information about each dataset](#162-recording-information-about-each-dataset)
  - [16.3 Analysing validation results](#163-analysing-validation-results)
- [17. Comparison with other OntoLex validation approaches](#17-comparison-with-other-ontolex-validation-approaches)
- [18. Contributing to the project](#18-contributing-to-the-project)
  - [18.1 Before modifying the shapes](#181-before-modifying-the-shapes)
  - [18.2 Adding tests](#182-adding-tests)
  - [18.3 Using Git](#183-using-git)
  - [18.4 Good development practices](#184-good-development-practices)
- [19. Suggested starting tasks for new contributors](#19-suggested-starting-tasks-for-new-contributors)
  - [Task 1: Familiarisation](#task-1-familiarisation)
  - [Task 2: Installation](#task-2-installation)
  - [Task 3: Practical validation](#task-3-practical-validation)
  - [Task 4: Understanding the tests](#task-4-understanding-the-tests)
  - [Task 5: Empirical evaluation (ready to begin)](#task-5-empirical-evaluation-ready-to-begin)
  - [Task 6: Constraint coverage audit (deferred)](#task-6-constraint-coverage-audit-deferred)
- [20. Glossary](#20-glossary)
- [21. References and further reading](#21-references-and-further-reading)
  - [Semantic Web standards](#semantic-web-standards)
  - [Linguistic linked data](#linguistic-linked-data)
  - [Software documentation](#software-documentation)
- [22. License](#22-license)
- [23. Project status](#23-project-status)

## 1. Introduction

SHACL4OntoLex is a research project concerned with the validation of linguistic linked data represented using the OntoLex-lemon model.

The repository contains a draft collection of SHACL shapes, documentation explaining the motivation behind the individual constraints, and an automated test suite for evaluating their behaviour. It also includes an earlier practice lexicon and previous versions of the shapes.

The project has three main objectives:

1. To develop a systematic and linguistically motivated set of SHACL constraints for OntoLex-lemon.
2. To investigate how SHACL can complement existing Semantic Web technologies in the validation of linguistic and lexicographic resources.
3. To evaluate the proposed constraints using both controlled examples and real-world linguistic linked data resources.

The shapes are currently a research prototype. They are not an official W3C validation standard for OntoLex-lemon.

## 2. Background: RDF, OWL, OntoLex and SHACL

This section provides a brief introduction to the technologies used in the project.

### 2.1 RDF

The Resource Description Framework (RDF) is a standard for representing structured information in the form of graphs.

Information in RDF is expressed using triples, each consisting of:

- A subject: the entity being described.
- A predicate: a property or relationship.
- An object: another entity or a literal value.

For example, the following RDF statements describe an English lexical entry and its canonical form:

```turtle
@prefix : <https://example.org/lexicon/> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .

:cat a ontolex:LexicalEntry ;
    ontolex:canonicalForm :catForm .

:catForm a ontolex:Form ;
    ontolex:writtenRep "cat"@en .
```

This example is written in Turtle, a human-readable syntax for RDF. Turtle files generally have the extension `.ttl`.

The notation `a` is an abbreviation for `rdf:type` and indicates that a resource belongs to a particular class.

The notation `"cat"@en` represents a string with an English language tag.

### 2.2 OntoLex-lemon

OntoLex-lemon is an RDF-based model for representing lexical and linguistic information.

It provides classes and properties for describing lexical entries, forms, senses, lexical concepts, syntactic information, translations and other aspects of lexical resources.

The original OntoLex-lemon model is organised into five principal modules:

| Module | Purpose |
| --- | --- |
| OntoLex Core | Lexical entries, forms, senses, concepts and references |
| Synsem | Syntactic and semantic information |
| Decomp | Decomposition of complex lexical entries |
| Vartrans | Lexical variation, semantic relations and translation |
| LIME | Metadata about lexicons and lexical datasets |

The principal reference for this project is the [OntoLex-lemon Community Report of 10 May 2016](https://www.w3.org/2016/05/ontolex/).

Readers who are unfamiliar with OntoLex are encouraged to begin with Section 3 of that report, which introduces the core model.

### 2.3 OWL and automated reasoning

OntoLex-lemon is formally described using the Web Ontology Language (OWL).

OWL allows us to describe the meaning of classes and properties and to draw logical conclusions from RDF data.

For example, an ontology can specify that the values of a particular property belong to a particular class. A reasoning engine can then use this information to infer the class membership of a resource.

However, OWL was not designed primarily as a language for checking whether datasets contain all the information expected by their creators or users.

One important reason for this is the open-world assumption. Under this assumption, the absence of a statement does not necessarily mean that the statement is false.

For example, the absence of an explicitly represented lexical form does not necessarily constitute an OWL inconsistency. The form might exist even though it has not been described in the available graph.

From a lexicographic perspective, however, we might consider a lexical entry without any represented form to be incomplete or incorrectly encoded.

### 2.4 SHACL

SHACL stands for Shapes Constraint Language.

It is a W3C standard designed for validating RDF graphs against explicitly formulated constraints.

A SHACL shape describes conditions that particular RDF resources are expected to satisfy.

For example, a shape might specify that:

- A lexical entry must have at least one lexical form.
- A lexical entry must not have more than one canonical form.
- A written representation must be a language-tagged string.
- A statistical count must be a non-negative integer.

SHACL validation produces a report indicating whether the data conforms to the specified requirements and identifying any detected problems.

SHACL and OWL should not be regarded as competing technologies. They serve different, complementary purposes.

This project investigates how SHACL can be used alongside OWL and automated reasoning to improve the quality and usability of linguistic linked data.

Further information is available in the [W3C SHACL Recommendation](https://www.w3.org/TR/shacl/).

## 3. Our approach to validation

The shapes in this repository were developed through a systematic examination of the OntoLex-lemon Community Report, supplemented by examination of available ontology axioms and consideration of linguistic and lexicographic practices.

We have not attempted simply to translate every OWL axiom into a SHACL constraint.

Such a translation would overlook important differences between the purposes of an ontology and those of a data validation profile.

### 3.1 Sources of constraints

We distinguish three principal sources of validation requirements:

| Source | Explanation |
| --- | --- |
| OWL-derived | A constraint motivated by an axiom in the formal ontology |
| Guideline-derived | A constraint motivated by a requirement or recommendation in the OntoLex documentation |
| Additional | A data-quality requirement proposed by this project |

A constraint may be motivated by more than one of these sources.

Additional requirements should not be presented as if they were official requirements of the OntoLex model.

The detailed motivation behind individual constraints is documented in [SHACL4OntoLex.md](docs/SHACL4OntoLex.md).

### 3.2 General design principles

The following principles guide the development of the shapes:

- Avoid unnecessary restrictions on legitimate linguistic and lexicographic modelling practices.
- Avoid requiring automated inference wherever reasonably possible.
- Accommodate alternative RDF representations of the same linguistic information.
- Prefer SHACL Core constraints over more complex SHACL-SPARQL constraints where possible.
- Distinguish serious validation problems from less serious issues.
- Avoid imposing requirements that depend on a particular language or linguistic theory.
- Allow the use of additional vocabularies and ontologies.
- Document and justify individual modelling decisions.
- Test both what the shapes prohibit and what they deliberately permit.

### 3.3 Errors and warnings

The project makes use of two principal SHACL severity levels:

| Severity | Interpretation |
| --- | --- |
| `sh:Violation` | The data does not satisfy a requirement of the validation profile |
| `sh:Warning` | The data presents a potential problem that may nevertheless be acceptable in certain contexts |

For example, a lexical entry without any lexical form generates a violation.

A lexical sense without an explicit reference generates a warning, since many traditional lexicographic resources describe meanings without linking them to entities in an external ontology.

A warning should therefore be interpreted in the context of the resource being validated.

Note that, under standard SHACL validation behaviour, a warning can also cause the overall validation report to indicate non-conformance. This does not mean that warnings and violations have the same significance.

### 3.4 Validation without inference

The current test suite runs SHACL validation without enabling RDFS or OWL inference.

This makes it possible to investigate what information is explicitly represented in a dataset and to avoid dependence on a particular reasoning configuration.

Where possible, the shapes accommodate alternative ways of expressing information.

For example, an association between a lexical entry and a lexical sense may be represented using either `ontolex:sense` or its inverse, `ontolex:isSenseOf`.

The shapes can check such relationships without requiring both triples to be explicitly present.

This approach does not mean that automated reasoning is unnecessary or undesirable. It simply means that inference is not a prerequisite for the current validation profile.

One consequence is that resources whose required class memberships can only be established through ontology inference may generate validation results when inference is disabled.

### 3.5 Property domains

We do not systematically translate OWL property domain axioms into SHACL constraints.

The use of an OntoLex property on a resource without an explicitly asserted OntoLex class does not necessarily indicate an error.

Systematically imposing domain restrictions could also make it more difficult to integrate OntoLex with other models.

Instead, domain-related checks are introduced selectively where they serve a specific validation purpose.

## 4. Scope of the current shapes

The development of the shapes follows the organisation of the 2016 OntoLex Community Report.

### 4.1 OntoLex Core

The core module receives the most detailed treatment.

The shapes address:

- Lexical entries and their forms.
- Canonical and other forms.
- Written and phonetic representations.
- Morphological patterns.
- Denotation.
- Lexical senses and their associated entries.
- References.
- Usage information.
- Lexical concepts.
- Concept sets.

Some important modelling decisions are:

- A lexical entry must have at least one lexical form.
- A canonical form is not obligatory.
- A lexical entry may have at most one canonical form.
- A form must have a written representation.
- A lexical sense must be associated with exactly one lexical entry.
- The absence of a reference for a lexical sense generates a warning.
- Lexical concepts do not necessarily have to be lexicalised.
- The shapes do not require the materialisation of inverse relationships.

The absence of a mandatory canonical form is intentional. Not all linguistic and lexicographic traditions organise lexical information around a single privileged lemma.

### 4.2 Synsem

The Synsem module describes syntactic behaviour and the relationship between syntactic and semantic information.

The current validation profile adopts a relatively lightweight approach.

It checks selected relationships involving:

- Syntactic frames.
- Syntactic arguments.
- Ontology mappings.
- Correspondences between syntactic and semantic arguments.
- Markers.
- Submappings.
- Optionality.
- Conditions.

The objective is to detect clear structural problems without imposing an unnecessarily restrictive model of syntax or semantics.

### 4.3 Decomp

The Decomp module represents the internal structure of complex lexical entries.

The current shapes check selected relationships involving:

- Subterms.
- Components.
- Correspondences between components and other resources.

The shapes deliberately avoid imposing requirements concerning ordering, completeness or particular theories of phrase structure.

### 4.4 Vartrans

The Vartrans module describes lexical variation, semantic relationships and translation.

The current shapes address:

- Relations between lexical entries.
- Relations between lexical senses.
- Relations between lexical concepts.
- Translation relationships.
- Reified lexico-semantic relations.
- Translation sets.

A reified lexico-semantic relation is expected to connect exactly two distinct endpoints.

The shapes also check that specialised relation types connect appropriate kinds of resources.

The profile does not impose a universal classification of semantic relationships or require every relation to have a category.

### 4.5 LIME

The LIME module describes metadata about lexicons and lexical datasets.

The current shapes address:

- Lexicon membership.
- Language metadata.
- Linguistic catalogues.
- Lexicalization sets.
- Lexical linksets.
- Conceptualization sets.
- Dataset partitions.
- Statistical information.

For example, statistical counts are checked to ensure that they are represented as non-negative integers.

The current shapes do not attempt to recalculate every statistical value from the contents of the dataset.

They also do not systematically check consistency between the language declared for a lexicon and the language tags of all its lexical forms.

### 4.6 Linguistic descriptions and exclusions

Section 8 of the OntoLex Community Report concerns linguistic descriptions.

This section is deliberately excluded from systematic validation in the current profile.

Linguistic descriptions frequently depend on external vocabularies, language-specific categories and particular theoretical assumptions.

More specialised validation profiles could be developed for these purposes in the future.

A limited warning concerning multiple LexInfo part-of-speech values is included in the core shapes.

The remaining sections of the Community Report concerning broader applications and publication are outside the current validation scope.

## 5. Repository structure

The repository is organised around three main components: the shapes, their documentation and their tests.

```text
SHACL4OntoLex/
|
|-- README.md
|-- LICENSE
|-- requirements.txt
|-- .gitignore
|
|-- shapes/
|   `-- ontolex-shapes.ttl
|
|-- docs/
|   `-- SHACL4OntoLex.md
|
|-- tests/
|   |-- test_shapes.py
|   |-- test_ontolex_entries.py
|   |-- test_ontolex_forms.py
|   |-- test_ontolex_semantics.py
|   |-- test_ontolex_senses.py
|   |-- test_ontolex_usage.py
|   |-- test_ontolex_concepts.py
|   |-- test_synsem.py
|   |-- test_decomp.py
|   |-- test_vartrans.py
|   `-- test_lime.py
|
|-- scripts/
|   `-- validate_dataset.py
|
|-- datasets/
|   `-- example.ttl
|
|-- reports/ (generated locally)
|
|-- legacy/
|   |-- ontolex-shapes-original.ttl
|   `-- test_lex.ttl
|
`-- .github/
    `-- workflows/
        `-- validate.yml
```

### Important files

| File or directory | Purpose |
| --- | --- |
| `shapes/ontolex-shapes.ttl` | The current consolidated SHACL shapes |
| `docs/SHACL4OntoLex.md` | Detailed discussion and justification of the shapes |
| `tests/` | Automated tests for the shapes |
| `requirements.txt` | Python packages required to run the tests |
| `scripts/validate_dataset.py` | Reusable dataset validation and reporting pipeline |
| `datasets/example.ttl` | Demonstration dataset with deliberate problems |
| `reports/` | Locally generated experiment outputs |
| `legacy/` | Earlier material retained for historical reference |
| `.github/workflows/` | Configuration for automated testing on GitHub |
| `.gitignore` | Specifies temporary and local files that Git should ignore |
| `LICENSE` | Licensing information |

The detailed documentation follows the section numbering of the OntoLex Community Report. Some of its explanations are currently written in Italian.

The repository also includes a dataset validation script and a demonstration dataset. The coverage audit remains planned.

## 6. Getting started

The following instructions assume no previous experience with Python programming.

It is not necessary to be a Python programmer to run the validator or the existing tests.

### 6.1 Required software

Install the following software:

- [Python](https://www.python.org/downloads/), preferably Python 3.12.
- [Git](https://git-scm.com/downloads), for downloading and updating the repository.
- A text editor, such as [Visual Studio Code](https://code.visualstudio.com/).

Visual Studio Code is optional, but it is useful for inspecting Turtle files, Python scripts and Markdown documentation.

On Windows, ensure that Python is added to the system PATH during installation, if this option is offered.

### 6.2 Opening a terminal

A terminal allows you to enter commands that instruct your computer to perform particular operations.

On Windows, you can use PowerShell.

On macOS or Linux, you can use the standard Terminal application.

To check that Python and Git are installed, enter:

```bash
python --version
git --version
```

On some macOS and Linux systems, you may need to use `python3` instead of `python`.

### 6.3 Downloading the repository

Enter the following commands in your terminal:

```bash
git clone https://github.com/anasfkhan81/SHACL4OntoLex.git
cd SHACL4OntoLex
```

The first command downloads a local copy of the repository.

The second command moves you into the project directory.

Unless otherwise specified, the commands in this README should be run from this directory.

If you have already downloaded the repository, you do not need to clone it again. Instead, navigate to your existing project directory.

To download subsequent changes from GitHub, use:

```bash
git pull
```

### 6.4 Creating a Python virtual environment

A virtual environment is an isolated collection of Python packages used by a particular project.

It helps prevent conflicts between software packages required by different projects.

Create a virtual environment using:

```bash
python -m venv .venv
```

On systems where Python is called `python3`, use:

```bash
python3 -m venv .venv
```

You only need to create the virtual environment once.

### 6.5 Activating the virtual environment

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

After activation, you should normally see `(.venv)` at the beginning of your terminal prompt.

If PowerShell prevents the activation script from running, you can instead invoke the virtual environment's Python interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The virtual environment should be activated whenever you open a new terminal to work on the project.

### 6.6 Installing the required packages

With the virtual environment activated, run:

```bash
python -m pip install -r requirements.txt
```

The file `requirements.txt` specifies the packages needed by the project.

The three principal packages are:

| Package | Purpose |
| --- | --- |
| RDFLib | Reading, writing and manipulating RDF graphs in Python |
| pySHACL | Performing SHACL validation |
| pytest | Running automated tests |

These packages are installed automatically by the command above.

You do not need to download them individually.

## 7. Validating an OntoLex dataset

There is an important distinction between validating a dataset and testing the SHACL shapes themselves.

**Dataset validation** checks whether a particular RDF resource conforms to the shapes.

**Testing the shapes** checks whether the shapes behave as expected when presented with controlled examples.

### 7.1 Creating a small example dataset

Create a file called `example.ttl` in the root directory of the repository.

Add the following RDF:

```turtle
@prefix : <https://example.org/lexicon/> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

:cat a ontolex:LexicalEntry ;
    rdfs:label "cat"@en ;
    ontolex:canonicalForm :catForm .

:catForm a ontolex:Form ;
    ontolex:writtenRep "cat"@en .
```

This is a minimal lexical entry with a canonical form and a written representation.

### 7.2 Running SHACL validation

With the virtual environment activated, enter:

```bash
pyshacl -s shapes/ontolex-shapes.ttl -i none -f human example.ttl
```

The different parts of this command mean:

| Argument | Meaning |
| --- | --- |
| `pyshacl` | Run the SHACL validation engine |
| `-s` | Specify the file containing the shapes |
| `-i none` | Disable additional inference |
| `-f human` | Produce a human-readable validation report |
| `example.ttl` | Specify the RDF dataset to validate |

For the example above, the expected result is:

```text
Validation Report
Conforms: True
```

This means that the dataset satisfies the applicable constraints in the current shapes.

It does not mean that the dataset is linguistically complete or correct in every possible respect.

### 7.3 Introducing a deliberate error

Try removing the language tag from the written representation:

```turtle
:catForm a ontolex:Form ;
    ontolex:writtenRep "cat" .
```

Run the same validation command again.

This time, the expected result is a validation violation, because the current profile requires written representations to be language-tagged strings.

Restore the language tag after completing the exercise.

### 7.4 Validating another dataset

Replace `example.ttl` with the path to the dataset you want to validate.

For example:

```bash
pyshacl -s shapes/ontolex-shapes.ttl -i none -f human my-lexicon.ttl
```

If the filename contains spaces, enclose it in quotation marks.

```bash
pyshacl -s shapes/ontolex-shapes.ttl -i none -f human "my lexicon.ttl"
```

The input dataset must be available locally in an RDF format supported by the validation engine.

### 7.5 Saving validation reports

To save a human-readable report to a file:

```bash
pyshacl -s shapes/ontolex-shapes.ttl -i none -f human -o validation-report.txt example.ttl
```

To save the report as RDF in Turtle format:

```bash
pyshacl -s shapes/ontolex-shapes.ttl -i none -f turtle -o validation-report.ttl example.ttl
```

RDF validation reports are particularly useful for research because they can be analysed automatically.

### 7.6 Using the research validation script (recommended)

The repository includes `scripts/validate_dataset.py`, which runs pySHACL and saves structured reports automatically. No Python programming is required.

From the repository root, activate the virtual environment (Section 6) and run:

```bash
python scripts/validate_dataset.py datasets/example.ttl
```

Unlike the manually created `example.ttl` in Section 7.1, the supplied `datasets/example.ttl` deliberately contains two problems: a written representation without a language tag and a lexical sense without a reference. The demonstration run produced one violation and one warning, affecting two resources. Non-conformance is therefore expected.

### 7.7 Validating your own datasets

Download an RDF file, place it in `datasets/`, and use its actual filename. For example, if you have downloaded a file named `my-lexicon.ttl`, run:

```bash
python scripts/validate_dataset.py datasets/my-lexicon.ttl
```

The filename above is illustrative: the file must exist before running the command. If you see `Dataset not found`, check the filename and directory. On Windows use `Get-ChildItem datasets`; on macOS/Linux use `ls datasets`.

The script accepts local RDF graphs. Common formats are detected from file extensions; if necessary specify the format explicitly, for example `--format xml` for RDF/XML or `--format nt` for N-Triples. Remote SPARQL endpoints and selection of individual named graphs are not currently supported.

### 7.8 Output files and how to use them

Each run normally creates a timestamped directory under `reports/<dataset-name>/`. Open this directory in your file manager (on Windows, `Invoke-Item reports`).

| File | Purpose |
| --- | --- |
| `validation-report.txt` | Human-readable report; start here to understand individual problems |
| `validation-report.ttl` | RDF validation report for programmatic analysis or SPARQL |
| `results.csv` | Individual validation results, including focus node, value, path, source shape, component and message |
| `summary.csv` | Counts grouped by severity, source shape, constraint component and path, with distinct focus-node counts |
| `metadata.json` | Dataset and shapes paths, SHA-256 checksums, software versions, inference settings, counts and timings |

Open the CSV files in Excel or another spreadsheet application. If all columns appear in one column, import the file using a comma delimiter and UTF-8 encoding.

Start with `summary.csv` to identify recurring issues, then filter `results.csv` to examine individual examples. Consult the text report and the detailed methodological documentation before deciding whether a result indicates a genuine linguistic problem.

Identifiers beginning with `_:` are RDF blank nodes. Anonymous shapes and complex property paths may appear as long identifiers rather than readable names. For instance, the missing-reference warning uses an alternative path involving `ontolex:reference` and the inverse of `ontolex:isReferenceOf`. Consult the RDF or text report to interpret these identifiers. Improving their presentation remains a future task.

Do not add distinct-focus-node counts across groups to calculate a dataset-wide total: the same resource may occur in multiple groups. Use the overall count in `metadata.json` instead. Explicit class counts in that file do not automatically include instances of subclasses. Nested report details, where present, may also contribute to result counts.

### 7.9 Optional validation settings

Display all available options:

```bash
python scripts/validate_dataset.py --help
```

Run the supplied example with RDFS inference:

```bash
python scripts/validate_dataset.py datasets/example.ttl --inference rdfs
```

The default is `none`; other supported settings are `owlrl` and `both`. No separate ontology file is loaded by the script. Inference therefore depends on the information available to the validator, and does not automatically load the OntoLex ontologies.

Use `--shapes PATH` to select another shapes file, `--output DIRECTORY` to choose an output directory, and `--format FORMAT` to specify the RDF input format. Use a fresh output directory for each experiment to avoid overwriting reports.

### 7.10 Reproducibility and responsible data handling

The metadata records SHA-256 checksums (digital fingerprints) of the input and shapes files, together with the versions of RDFLib and pySHACL. Retain the original input files and record their source, licence, download date and any preprocessing separately. Checksums identify file contents but do not replace this provenance information.

The default Git ignore rules are intended to exclude local datasets (except the demonstration file) and generated reports. Check `git status` before committing and do not upload third-party datasets or reports without checking their licences and any confidentiality requirements.

The pipeline has been demonstrated on the small supplied example. Its behaviour and performance on large or heterogeneous real-world datasets remain to be evaluated. It loads the graph into memory, and its reporting may be slow for very large numbers of results.

## 8. Understanding a validation report

A validation report contains information about the problems detected in the dataset.

A typical report may contain information such as:

```text
Conforms: False

Constraint Violation in DatatypeConstraintComponent:
    Severity: sh:Violation
    Focus Node: :catForm
    Value Node: Literal("cat")
    Result Path: ontolex:writtenRep
```

The most important elements are:

| Element | Meaning |
| --- | --- |
| Conforms | Whether the dataset satisfies the applicable constraints |
| Severity | Whether the result is a warning or a violation |
| Focus Node | The resource being validated |
| Value Node | The particular value involved in the problem |
| Result Path | The property or property path being checked |
| Source Shape | The shape responsible for the validation result |
| Constraint Component | The particular kind of constraint that failed |
| Message | An explanation of the problem, where available |

### 8.1 Multiple violations for a single value

A single incorrectly represented RDF value can generate more than one validation result.

For example, consider the following metadata:

```turtle
:lexicon lime:lexicalEntries "100" .
```

The value `"100"` is a string rather than an integer.

If a shape requires both an integer datatype and a numerical value greater than or equal to zero, this string may violate both constraints.

The validation report will therefore contain two results even though only one RDF value is problematic.

This distinction is important when interpreting validation reports and calculating statistics about dataset quality.

The number of validation results is not necessarily equal to the number of problematic resources or RDF statements.

### 8.2 Interpreting warnings

A warning should be examined in the context of the resource.

For example, a lexical sense without an external reference may be perfectly understandable in a traditional dictionary.

The warning indicates that the resource does not satisfy a recommendation of our validation profile. It does not necessarily mean that the underlying linguistic modelling is incorrect.

## 9. Understanding the SHACL shapes

The main shapes file is:

```text
shapes/ontolex-shapes.ttl
```

Like an OntoLex dataset, a SHACL shapes graph is represented in RDF.

Consider the following simplified example:

```turtle
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix : <https://example.org/shapes/> .

:LexicalEntryShape a sh:NodeShape ;
    sh:targetClass ontolex:LexicalEntry ;
    sh:property [
        sh:path ontolex:canonicalForm ;
        sh:maxCount 1 ;
        sh:class ontolex:Form ;
        sh:severity sh:Violation ;
    ] .
```

The different elements have the following meanings:

| SHACL term | Explanation |
| --- | --- |
| `sh:NodeShape` | A shape describing requirements for RDF resources |
| `sh:targetClass` | Identifies the class of resources to be validated |
| `sh:property` | Introduces requirements concerning a property |
| `sh:path` | Specifies the property or relationship to check |
| `sh:maxCount` | Specifies the maximum number of permitted values |
| `sh:class` | Specifies the required class of the values |
| `sh:severity` | Specifies the seriousness of a validation result |

This simplified shape checks that lexical entries have no more than one canonical form and that any canonical form belongs to the class `ontolex:Form`.

The actual shapes in the repository contain additional constraints.

### 9.1 Frequently used constraint components

| Constraint | Purpose |
| --- | --- |
| `sh:minCount` | Requires a minimum number of values |
| `sh:maxCount` | Restricts the maximum number of values |
| `sh:class` | Requires a particular RDF class |
| `sh:datatype` | Requires a particular literal datatype |
| `sh:nodeKind` | Restricts values to IRIs, blank nodes or literals |
| `sh:minInclusive` | Specifies a lower bound for comparable values |
| `sh:or` | Allows alternative conditions |
| `sh:qualifiedMinCount` | Requires a minimum number of values satisfying another shape |

### 9.2 Alternative property paths

Some information can be represented in several different ways in OntoLex.

For example, the association between a lexical entry and a form can be represented using different properties:

- `ontolex:lexicalForm`
- `ontolex:canonicalForm`
- `ontolex:otherForm`

SHACL alternative property paths allow us to check these properties together.

This is useful because we do not want to require redundant RDF statements simply to satisfy the validation profile.

Inverse property paths are used for similar reasons.

## 10. The automated test suite

The repository contains an extensive collection of automated tests.

These tests are written in Python and use the pytest framework.

The purpose of the tests is not to validate a single large dictionary. Instead, they check the behaviour of the shapes using many small, controlled RDF examples.

### 10.1 Why automated testing is important

Suppose we introduce a new constraint or modify an existing one.

The modification may solve one problem but inadvertently introduce another.

By rerunning the automated tests, we can check whether previously supported modelling patterns still behave as expected.

This is known as regression testing.

Automated tests also make our research more reproducible, since other researchers can run the same experiments using the same RDF examples.

### 10.2 Positive and negative tests

The test suite includes both positive and negative examples.

A positive test contains RDF data that should satisfy the relevant constraints.

A negative test contains deliberately problematic RDF data that should generate one or more warnings or violations.

For example:

| Test scenario | Expected result |
| --- | --- |
| Lexical entry with a valid form | Conforms |
| Lexical entry without any form | Violation |
| Lexical entry with two canonical forms | Violation |
| Form with a language-tagged written representation | Conforms |
| Form with an untagged written representation | Violation |
| Lexical sense without a reference | Warning |
| Negative lexical entry count | Violation |

The tests also include examples of modelling choices that we deliberately permit.

These are important because a validation profile should not reject legitimate data merely because it uses a less common representation.

### 10.3 Organisation of the tests

| Test file | Subject |
| --- | --- |
| `test_shapes.py` | Basic checks on the shapes graph |
| `test_ontolex_entries.py` | Lexical entries |
| `test_ontolex_forms.py` | Forms |
| `test_ontolex_semantics.py` | Denotation and semantics |
| `test_ontolex_senses.py` | Lexical senses and references |
| `test_ontolex_usage.py` | Usage information |
| `test_ontolex_concepts.py` | Lexical concepts and concept sets |
| `test_synsem.py` | Synsem |
| `test_decomp.py` | Decomp |
| `test_vartrans.py` | Vartrans |
| `test_lime.py` | LIME metadata |

The initial suite contains more than 500 controlled tests.

### 10.4 Running all the tests

From the root directory of the repository, with the virtual environment activated, run:

```bash
python -m pytest -v
```

The option `-v` requests verbose output, showing the names and results of individual tests.

For a shorter report, use:

```bash
python -m pytest -q
```

At the end of the run, pytest displays a summary indicating how many tests passed or failed.

### 10.5 Running tests for an individual module

To test only the LIME module:

```bash
python -m pytest tests/test_lime.py -v
```

To test only the Synsem module:

```bash
python -m pytest tests/test_synsem.py -v
```

To test only lexical entries:

```bash
python -m pytest tests/test_ontolex_entries.py -v
```

The same procedure can be used for any other test file.

### 10.6 Running an individual test

The `-k` option allows you to select tests whose names contain a particular expression.

For example:

```bash
python -m pytest tests/test_lime.py -k lexicon_string_entry_count -v
```

This is useful when investigating a particular problem.

### 10.7 Investigating failed tests

To obtain a relatively compact description of failed tests:

```bash
python -m pytest --tb=short -q
```

To rerun only tests that failed during the previous run:

```bash
python -m pytest --lf -v
```

A failed test does not automatically mean that the SHACL shapes are incorrect.

There are several possible explanations:

- The shape contains an incorrect constraint.
- The test contains incorrectly constructed RDF.
- The expected result of the test is incorrect.
- The validation engine behaves differently from what was anticipated.
- Another constraint generates an additional validation result.

The cause should be investigated before either the shapes or the tests are modified.

## 11. How the tests are implemented

This section is intended for researchers who want to understand or extend the test suite.

It is not necessary to understand all the Python code in order to run the tests.

### 11.1 Test cases

Most test files contain a collection of test cases called `CASES`.

Each case generally consists of four elements:

```python
(
    test_name,
    rdf_data,
    expected_violations,
    expected_warnings
)
```

For example, a test case in the LIME module checks what happens when the number of lexical entries is represented as a negative integer.

```python
(
    "lexicon_negative_entry_count",
    VALID_LEXICON + ":lexicon lime:lexicalEntries -1 .",
    1, 0
)
```

The four elements mean:

1. The name of the test.
2. The RDF data to validate.
3. The expected number of violations.
4. The expected number of warnings.

In this example, we expect one violation and no warnings.

### 11.2 Shared RDF examples

Many tests make use of a shared RDF graph containing correctly represented lexical entries, forms or other resources.

This graph is generally called `BASE`.

Individual tests add RDF statements to this base graph.

The advantage of this approach is that we can introduce a particular problem without having to reconstruct an entire valid lexicon for every test.

It also reduces the risk that a test fails because of unrelated missing information.

### 11.3 Parametrised tests

Rather than writing a separate Python function for every RDF example, we use parametrised tests.

This allows pytest to execute the same validation procedure with many different RDF examples and expected results.

Some groups of tests are also generated automatically using Python loops.

For example, the LIME tests check different numerical datatypes across multiple statistical properties and dataset classes.

This is why a single test file can contain hundreds of individual test cases.

### 11.4 Validation procedure

For each test, the Python code performs the following operations:

1. Reads the SHACL shapes graph.
2. Constructs an RDF data graph.
3. Runs pySHACL validation.
4. Counts the violations in the validation report.
5. Counts the warnings in the validation report.
6. Compares these numbers with the expected results.
7. Checks the overall conformance status.

The test passes only if the actual results agree with the expected results.

### 11.5 Passing a negative test

An important distinction is that a passing test does not necessarily mean that the RDF data conforms to the shapes.

A negative test passes when the validator correctly detects the deliberately introduced problem.

For example:

| RDF data | Expected violations | Actual violations | Test result |
| --- | --- | --- | --- |
| Valid data | 0 | 0 | PASS |
| Invalid data | 1 | 1 | PASS |
| Invalid data | 1 | 0 | FAIL |
| Invalid data | 1 | 2 | FAIL |

The last example illustrates why it is important to distinguish between the number of problematic RDF values and the number of SHACL validation results.

## 12. Preliminary structural checks

Before testing the behaviour of individual constraints, we perform three basic checks on the shapes file.

These are implemented in `tests/test_shapes.py`.

### File existence

Checks that the expected shapes file exists.

### Turtle syntax

Checks that the shapes graph can be successfully parsed as RDF.

A syntax error might result from a missing semicolon, an incorrectly written IRI or an undeclared namespace.

### Meta-SHACL validation

Checks the shapes graph against the structural requirements of SHACL itself.

In other words, we use SHACL to check whether our SHACL shapes are correctly constructed.

Passing these preliminary tests does not establish that the shapes express the intended linguistic requirements. This is the purpose of the subsequent behavioural tests.

## 13. Automated testing on GitHub

The repository includes a GitHub Actions workflow intended to run the automated tests whenever changes are pushed to GitHub or a pull request is submitted.

The configuration file is:

```text
.github/workflows/validate.yml
```

GitHub Actions provides a form of continuous integration (CI).

This means that the tests can be run automatically on GitHub, independently of the computer used to develop the shapes.

To inspect the results:

1. Open the repository on GitHub.
2. Select the **Actions** tab.
3. Select the relevant validation workflow.
4. Open the most recent workflow run.
5. Inspect the test results.

A successful workflow indicates that the tests passed in the GitHub environment.

A failed workflow should be investigated by examining its output.

The tests can also be run manually on a local computer, as described above.

## 14. Current development status

The initial development phase has produced a consolidated collection of shapes covering all five original OntoLex modules.

The controlled test suite has been implemented and has passed local testing.

However, the project is not yet complete.

| Activity | Status |
| --- | --- |
| Examination of OntoLex guidelines | Initial review completed |
| Definition of validation principles | Completed |
| Development of the initial shapes | Completed |
| Consolidation of shapes into one Turtle file | Completed |
| Preliminary structural tests | Passed |
| Controlled behavioural tests | Passed locally |
| Dataset validation and CSV reporting pipeline | Demonstration passed |
| Reproducibility metadata | Implemented; not independently inspected |
| Systematic constraint coverage audit | Deferred; planned |
| Refactoring of shared test infrastructure | Planned |
| Validation of real-world datasets | Planned |
| Comparison with other OntoLex validators | Planned |
| Further ontology cross-checking | Outstanding |
| Final research evaluation | Outstanding |

Passing the current test suite establishes that the shapes behave as expected for the selected examples.

It does not establish that every constraint has been adequately tested, that every OntoLex modelling pattern is supported, or that the shapes are suitable for every existing lexical resource.

These questions form part of the next phase of the project.

## 15. Next research task: constraint coverage audit

One of the next tasks is to establish how comprehensively the existing tests cover the shapes.

This is referred to as a coverage audit.

### 15.1 Why coverage matters

Having hundreds of passing tests is encouraging, but the number of tests alone does not tell us how thoroughly the shapes have been evaluated.

For example, a property shape may contain three different constraints:

```turtle
sh:class ontolex:Form ;
sh:nodeKind sh:BlankNodeOrIRI ;
sh:maxCount 1 ;
```

A test that checks the maximum number of forms does not necessarily check the required class or node kind.

We therefore need to identify the relationship between individual constraints and the tests that exercise them.

### 15.2 Proposed audit methodology

The audit will involve the following stages:

1. Extract an inventory of constraints from the consolidated shapes graph.
2. Identify the node shapes, property shapes and constraint components.
3. Collect the RDF validation reports generated by the existing tests.
4. Identify which shapes and constraint components produce validation results.
5. Compare the observed results with the constraint inventory.
6. Identify constraints for which negative test coverage is missing.
7. Add targeted tests where necessary.
8. Examine positive examples and alternative modelling patterns separately.
9. Document the results of the audit.

The audit should make use of the following properties in SHACL validation reports:

| Property | Information |
| --- | --- |
| `sh:sourceShape` | The shape responsible for the result |
| `sh:sourceConstraintComponent` | The type of constraint involved |
| `sh:focusNode` | The resource being validated |
| `sh:resultPath` | The property path involved |
| `sh:value` | The relevant RDF value |
| `sh:resultSeverity` | The severity of the result |

### 15.3 Proposed audit outputs

The following additional directories and files are envisaged:

```text
scripts/
    inventory_constraints.py
    audit_coverage.py

reports/
    constraint_inventory.csv
    constraint_coverage.csv
    coverage_summary.md
```

These are planned outputs rather than existing components of the initial implementation.

The CSV files will contain structured information that can be inspected using spreadsheet software.

The Markdown report will summarise the findings.

### 15.4 Limitations of automated coverage measurement

A constraint that generates a validation result has demonstrably been exercised in a negative example.

However, the absence of a validation result does not tell us whether a constraint was successfully evaluated or was never applied.

Positive coverage therefore requires additional evidence.

Other aspects requiring separate examination include:

- Different branches of alternative property paths.
- Different target classes.
- Nested logical constraints.
- Warning and violation severities.
- Deliberately permitted modelling alternatives.
- Interactions between different OntoLex modules.

Anonymous SHACL shapes represented as RDF blank nodes also require careful identification, since their identifiers may change when a graph is parsed again.

The audit methodology must address these issues before reporting formal coverage percentages.

## 16. Future research task: evaluation using real-world datasets

Exploratory validation of existing linguistic linked data resources can begin now using the pipeline in Section 7. The coverage audit is deferred and should be completed before making claims about comprehensive test coverage.

The objective is to investigate how the shapes behave when applied to RDF datasets developed by different researchers and institutions.

### 16.1 Selecting datasets

Datasets should ideally represent a range of:

- Languages.
- Lexicographic traditions.
- Resource types.
- OntoLex modules.
- Modelling practices.
- Dataset sizes.

The selection of resources should be documented so that the evaluation can be reproduced.

### 16.2 Recording information about each dataset

For every dataset, record:

- Dataset name.
- Source or download URL.
- Version or download date.
- Licensing information.
- Language or languages represented.
- Number of RDF triples.
- Number of lexical entries, where available.
- OntoLex modules used.
- Any preprocessing performed.
- Validation configuration.
- Validation results.

### 16.3 Analysing validation results

The results should not simply be interpreted as a list of errors.

Each category of validation result should be examined to establish whether it represents:

- An actual data-quality problem.
- A modelling practice permitted by OntoLex but not adequately accommodated by our shapes.
- Missing explicit information that might be supplied through inference.
- A difference between lexicographic traditions.
- A deliberate recommendation rather than an obligatory requirement.
- A limitation or error in the validation profile.

The empirical evaluation may therefore lead to revisions of the shapes.

Such revisions should be justified and documented rather than introduced solely to reduce the number of validation results.

## 17. Comparison with other OntoLex validation approaches

The project also envisages a comparison with existing SHACL-based OntoLex validators.

A preliminary discussion of an alternative collection of shapes associated with the OntoLex validator is included in Appendix A of the detailed documentation.

The comparison should distinguish between:

- Differences in coverage.
- Differences in severity.
- Differences in modelling philosophy.
- Differences in assumptions about inference.
- Technical implementation differences.
- Potential errors in either collection of shapes.

The objective is not simply to determine which validator produces fewer violations.

Instead, the comparison should investigate which kinds of linguistic and structural problems each approach detects, and whether its constraints are appropriate for the resources being validated.

The preliminary observations in the appendix should be treated as hypotheses requiring further verification.

## 18. Contributing to the project

Contributions are welcome in the form of:

- Improvements to the documentation.
- Additional RDF examples.
- Additional automated tests.
- Corrections to the shapes.
- Suggestions for alternative modelling approaches.
- Empirical evaluations of existing datasets.

### 18.1 Before modifying the shapes

Before introducing a new constraint or changing an existing one, establish:

1. What linguistic or structural problem is being addressed?
2. Is the requirement supported by the OntoLex guidelines?
3. Is it supported by a formal ontology axiom?
4. Is it an additional requirement proposed by the project?
5. Could the constraint reject legitimate linguistic data?
6. Should the constraint generate a warning or a violation?
7. Does it depend on inference?
8. Can it be expressed using SHACL Core?

The rationale should be documented in `docs/SHACL4OntoLex.md`.

### 18.2 Adding tests

When introducing a new constraint, add at least:

- A positive example that satisfies the constraint.
- A negative example that violates the constraint.

Where relevant, also add examples of alternative representations that should be accepted.

Run the complete test suite after modifying the shapes.

### 18.3 Using Git

Git records changes made to the files in the repository.

To inspect the current state of your local repository:

```bash
git status
```

To inspect changes that you have made:

```bash
git diff
```

To create a separate branch for a new task:

```bash
git switch -c my-development-task
```

A branch allows you to work on changes without immediately modifying the main development branch.

After editing and testing the relevant files, select the files to be included in a commit:

```bash
git add tests/test_lime.py
```

Create a commit with a short description of the changes:

```bash
git commit -m "Add tests for LIME statistical constraints"
```

Upload the branch to GitHub:

```bash
git push -u origin my-development-task
```

You can then create a pull request through the GitHub website.

A pull request allows other project members to inspect and discuss your changes before they are incorporated into the main branch.

### 18.4 Good development practices

- Download the latest changes before beginning a new task.
- Use separate branches for substantial modifications.
- Avoid committing temporary files or the Python virtual environment.
- Do not modify the shapes merely to make a test pass.
- Document changes to the intended behaviour of the shapes.
- Run the full test suite before submitting changes.
- Use descriptive commit messages.
- Discuss substantial linguistic or methodological decisions with the other project members.

## 19. Suggested starting tasks for new contributors

Researchers joining the project are encouraged to proceed in the following order.

### Task 1: Familiarisation

- Read this README.
- Read Section 3 of the OntoLex Community Report.
- Read the introduction to the W3C SHACL Recommendation.
- Examine the detailed project documentation.

### Task 2: Installation

- Download the repository.
- Create a Python virtual environment.
- Install the required packages.
- Run the complete test suite.

### Task 3: Practical validation

- Run the supplied demonstration dataset using the script in Section 7.6.
- Open the generated CSV and text reports and identify the expected warning and violation.
- Optionally create the separate minimal example in Section 7.1 and experiment with pySHACL directly.

### Task 4: Understanding the tests

- Open `tests/test_ontolex_entries.py`.
- Identify the RDF examples.
- Examine their expected numbers of warnings and violations.
- Run individual tests.
- Experiment with an additional test case on a separate development branch.

### Task 5: Empirical evaluation (ready to begin)

- Identify suitable OntoLex datasets.
- Record information about the datasets.
- Run the validator.
- Analyse and classify the results.

### Task 6: Constraint coverage audit (deferred)

- Examine the current shapes graph.
- Develop an inventory of constraints.
- Investigate how validation reports can be collected automatically.
- Identify potential gaps in the existing tests.
- Document the findings.

These tasks are intended to provide a gradual introduction to the project, including both its linguistic and technical aspects.

## 20. Glossary

| Term | Definition |
| --- | --- |
| RDF | A standard for representing information as graphs |
| Triple | An RDF statement consisting of a subject, predicate and object |
| Turtle | A human-readable syntax for RDF |
| IRI | An identifier for a resource |
| Blank node | An RDF resource without an explicit IRI |
| Literal | A value such as a string, number or date |
| Ontology | A formal description of classes, properties and relationships |
| OWL | A language for defining ontologies |
| OntoLex-lemon | An RDF-based model for lexical information |
| SHACL | A language for validating RDF graphs |
| Shape | A description of conditions that RDF resources should satisfy |
| Constraint | An individual validation requirement |
| Focus node | The RDF resource being validated |
| Inference | The derivation of additional information from existing statements |
| Validation report | A description of the results of SHACL validation |
| pySHACL | A Python implementation of SHACL validation |
| RDFLib | A Python library for working with RDF |
| pytest | A framework for running automated tests |
| Regression testing | Checking that changes have not broken previously supported behaviour |
| Coverage audit | An investigation of how comprehensively the tests exercise the constraints |
| Git | Software for tracking changes to files |
| GitHub | A platform for hosting and collaborating on Git repositories |
| Continuous integration | Automatically running tests when changes are submitted |

## 21. References and further reading

### Semantic Web standards

- W3C. [RDF 1.1 Concepts and Abstract Syntax](https://www.w3.org/TR/rdf11-concepts/).
- W3C. [RDF 1.1 Turtle](https://www.w3.org/TR/turtle/).
- W3C. [OWL 2 Web Ontology Language Primer](https://www.w3.org/TR/owl2-primer/).
- W3C. [Shapes Constraint Language (SHACL)](https://www.w3.org/TR/shacl/).
- W3C. [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/).

### Linguistic linked data

- W3C Ontology-Lexica Community Group. 2016. [Lexicon Model for Ontologies: Community Report](https://www.w3.org/2016/05/ontolex/).
- [LexInfo](https://lexinfo.net/).
- W3C. [SKOS Simple Knowledge Organization System Reference](https://www.w3.org/TR/skos-reference/).

### Software documentation

- [Python documentation](https://docs.python.org/3/).
- [RDFLib documentation](https://rdflib.readthedocs.io/).
- [pySHACL repository and documentation](https://github.com/RDFLib/pySHACL).
- [pytest documentation](https://docs.pytest.org/).
- [Git documentation](https://git-scm.com/doc).
- [GitHub Actions documentation](https://docs.github.com/en/actions).

## 22. License

See the [LICENSE](LICENSE) file for licensing information.

## 23. Project status

SHACL4OntoLex is an ongoing research project.

The current shapes and tests should be regarded as an initial, experimentally evaluated validation profile that will be refined through further coverage analysis, discussion and evaluation against real-world linguistic linked data.

Feedback, additional examples and contributions are welcome.
