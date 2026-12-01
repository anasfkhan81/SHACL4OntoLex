# SHACL4OntoLex: a practical guide for Digital Humanities researchers

This tutorial explains how to check an existing OntoLex-lemon lexical resource using SHACL4OntoLex. No programming experience is required. You do not need to modify the validation rules or understand their implementation.

## Contents

- [1. What does the validator do?](#1-what-does-the-validator-do)
- [2. Install the software](#2-install-the-software)
- [3. Download and prepare the validator](#3-download-and-prepare-the-validator)
- [4. Try the demonstration](#4-try-the-demonstration)
- [5. Validate your own dictionary](#5-validate-your-own-dictionary)
- [6. Read the results](#6-read-the-results)
- [7. Interpret the findings](#7-interpret-the-findings)
- [8. Common problems](#8-common-problems)
- [9. Using the validator again](#9-using-the-validator-again)

## 1. What does the validator do?

SHACL4OntoLex checks RDF lexical resources against a collection of rules (called *SHACL shapes*) developed for OntoLex-lemon. For example, it checks whether a lexical entry has a form and whether written representations have language tags.

It distinguishes between **violations** (requirements of this validation profile that are not satisfied) and **warnings** (potential problems or missing recommended information). A warning is not necessarily a linguistic error. The validator is a research prototype, not an official OntoLex certification service. It does not check spelling, the accuracy of translations or the correctness of etymologies.

## 2. Install the software

Install [Python](https://www.python.org/downloads/) (Python 3.12 is recommended). On Windows, select the option to add Python to PATH if offered. You may also install [Git](https://git-scm.com/downloads), but it is not required for this tutorial.

Open PowerShell on Windows (search for PowerShell in the Start menu), or Terminal on macOS/Linux. Type the following and press Enter:

```text
python --version
```

If you are using macOS or Linux and this does not work, try `python3 --version` instead.

## 3. Download and prepare the validator

Open the [SHACL4OntoLex repository](https://github.com/anasfkhan81/SHACL4OntoLex). Click **Code → Download ZIP**, extract the ZIP file, and locate the extracted folder containing `README.md`, `requirements.txt`, `shapes` and `scripts`.

Open a terminal in that folder. On Windows you can open the folder in File Explorer, type `powershell` in the address bar and press Enter. Alternatively, use `cd` followed by the folder path in quotation marks. On macOS/Linux use `cd` with the extracted folder's path.

### Windows (PowerShell)

Run these two commands, one at a time:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### macOS/Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

This creates a private Python environment for the project and installs the required packages. Internet access is needed for installation. You normally do this only once. The commands below use the environment's Python directly, so you do not need to activate it.

## 4. Try the demonstration

The repository includes a small example file, `datasets/example.ttl`, containing two deliberately introduced problems. Run the following command from the project folder.

**Windows:**

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset.py datasets/example.ttl
```

**macOS/Linux:**

```bash
.venv/bin/python scripts/validate_dataset.py datasets/example.ttl
```

The expected results are:

```text
Conforms: False
Violations: 1
Warnings: 1
Information results: 0
Distinct affected resources: 2
```

This is intentional: the demonstration contains a written form without a language tag and a lexical sense without a reference. If you see these results, the validator has successfully completed its demonstration.

## 5. Validate your own dictionary

You need a local RDF file, for example Turtle (`.ttl`), RDF/XML (`.rdf`) or N-Triples (`.nt`). A Word document, TEI XML dictionary or spreadsheet cannot be validated directly using this tool; it must first be converted to an appropriate RDF representation.

Copy your RDF file into the `datasets` folder. For illustration, suppose your file is called `my-dictionary.ttl`. **Replace this name in the commands below with your actual filename.** Keep the quotation marks, especially if the filename contains spaces.

**Windows:**

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset.py "datasets/my-dictionary.ttl"
```

**macOS/Linux:**

```bash
.venv/bin/python scripts/validate_dataset.py "datasets/my-dictionary.ttl"
```

The validator normally detects the RDF format from the file extension. For RDF/XML, if necessary, add `--format xml` at the end of the command. For Turtle use `--format turtle`.

The default settings do not enable additional RDF or OWL inference. The script does not edit your dictionary. If your resource is distributed across several files, validating one file alone may produce results caused by missing information in the other files. Ask the resource maintainer for a complete RDF export where appropriate.

## 6. Read the results

The terminal displays the overall result, the numbers of warnings and violations, the number of distinct affected resources and the validation time. It also prints the location of the saved reports.

Open the `reports` folder in File Explorer or Finder. Inside it, open the folder named after your dataset, then the timestamped folder for your latest run. Each run normally creates a new folder.

| File | What to use it for |
| --- | --- |
| `validation-report.txt` | Read explanations of individual problems in a text editor. Start here. |
| `summary.csv` | See how many results belong to each category. Open in Excel or LibreOffice Calc. |
| `results.csv` | Inspect individual affected resources, values and messages. |
| `metadata.json` | Find dataset statistics, software versions, settings and file checksums. |
| `validation-report.ttl` | Machine-readable RDF report for advanced analysis. Not needed for ordinary use. |

If a CSV opens in a single column, use your spreadsheet application's CSV import function and choose comma as the separator and UTF-8 as the encoding.

In the detailed results, the **focus node** is the resource being checked, the **path** identifies the property or relationship, and the **message** explains the problem where available. The **constraint component** identifies the kind of rule involved. For example, `MinCountConstraintComponent` indicates too few values and `DatatypeConstraintComponent` indicates an incorrect datatype.

Some shape and complex path identifiers begin with `_:`, followed by a long code. These are RDF blank-node identifiers, not errors in themselves. Use the message and text report to understand the corresponding rule.

## 7. Interpret the findings

A real example from the CHAMUçA project produced zero violations and 233 warnings: 127 concerning missing lexical sense references and 106 concerning missing labels. The overall result was nevertheless `Conforms: False`, because warnings also count towards formal non-conformance under the default settings.

A traditional dictionary may describe meanings through textual definitions without linking them to an external ontology. Missing references can therefore be a legitimate modelling choice. Similarly, a lexical entry may already have a readable canonical form even if it lacks an explicit `rdfs:label`.

Do not add artificial information merely to make the validator report fewer warnings. Examine the affected resources and decide whether the issue is a genuine encoding problem, a deliberate modelling decision, missing information in the exported graph, or a limitation of the shapes.

A single resource can generate several results. Conversely, zero violations does not establish that the resource is complete or linguistically correct, or even that all its resources were targeted by the shapes. The metadata counts explicit class assertions, not necessarily every instance of a subclass.

For research purposes, retain the original reports and record the dataset source, version or download date, licence and any preprocessing. The metadata file records the file checksums and validation configuration automatically. Local datasets and generated reports are normally excluded from Git tracking; keep a separate copy of results you wish to preserve or share, respecting the dataset licence.

## 8. Common problems

| Problem | What to do |
| --- | --- |
| Python is not recognised | Check that Python is installed and available on PATH. On macOS/Linux try `python3`. |
| Dataset not found | Check the actual filename, extension and folder. `my-dictionary.ttl` is only an example name. |
| Shapes file not found | Check that the full repository was extracted, including the `shapes` folder. |
| No module named pyshacl or rdflib | Repeat the package installation in Section 3 and use the environment's Python as shown. |
| RDF parsing error | Check the RDF syntax and file format. An XML file is not necessarily RDF/XML. |
| Conforms: False | Read the report. This is a validation outcome, not necessarily a software failure. |
| Many unexpected results | Check whether the export includes all relevant information and whether the resource uses OntoLex classes explicitly. Consult the project team before changing the data. |

To list the files in the datasets folder, use `Get-ChildItem datasets` in PowerShell or `ls datasets` on macOS/Linux.

## 9. Using the validator again

For subsequent sessions, open a terminal in the same project folder and repeat the validation command from Section 5 with the desired filename. There is normally no need to reinstall anything.

For further information, consult the [project README](https://github.com/anasfkhan81/SHACL4OntoLex), the [OntoLex Community Report](https://www.w3.org/2016/05/ontolex/) or the [SHACL Recommendation](https://www.w3.org/TR/shacl/). The README also explains how to run the automated tests and contribute to the project, should you wish to do so later.
