from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version
from time import perf_counter

import argparse
import csv
import hashlib
import json

from rdflib import Graph, Namespace, RDF
from rdflib.compare import to_canonical_graph
from pyshacl import validate


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SHAPES = ROOT / "shapes" / "ontolex-shapes.ttl"

SH = Namespace("http://www.w3.org/ns/shacl#")
ONTOLEX = Namespace("http://www.w3.org/ns/lemon/ontolex#")
LIME = Namespace("http://www.w3.org/ns/lemon/lime#")


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def sha256(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)

    return digest.hexdigest()


def main():

    parser = argparse.ArgumentParser(
        description="Validate an OntoLex RDF dataset using SHACL."
    )

    parser.add_argument(
        "dataset",
        type=Path,
        help="Path to the RDF dataset"
    )

    parser.add_argument(
        "--shapes",
        type=Path,
        default=DEFAULT_SHAPES,
        help="Path to the SHACL shapes file"
    )

    parser.add_argument(
        "--format",
        default=None,
        help="RDF input format, e.g. turtle, xml, nt"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output directory"
    )

    parser.add_argument(
        "--inference",
        choices=["none", "rdfs", "owlrl", "both"],
        default="none",
        help="Inference configuration"
    )

    args = parser.parse_args()

    dataset = args.dataset.resolve()
    shapes_file = args.shapes.resolve()

    if not dataset.is_file():
        parser.error(f"Dataset not found: {dataset}")

    if not shapes_file.is_file():
        parser.error(f"Shapes file not found: {shapes_file}")

    timestamp = datetime.now(timezone.utc)

    run_id = timestamp.strftime("%Y%m%dT%H%M%S%fZ")

    output = args.output or (
        ROOT / "reports" / dataset.stem / run_id
    )

    output.mkdir(parents=True, exist_ok=True)

    print("SHACL4OntoLex dataset validation")
    print("================================")
    print(f"Dataset: {dataset}")
    print(f"Shapes: {shapes_file}")
    print(f"Inference: {args.inference}")

    print("\nLoading RDF dataset...")

    load_start = perf_counter()

    data = Graph().parse(
        dataset,
        format=args.format
    )

    load_seconds = perf_counter() - load_start

    print(f"RDF triples: {len(data)}")

    shapes_original = Graph().parse(
        shapes_file,
        format="turtle"
    )

    shapes = Graph()

    for prefix, namespace in shapes_original.namespaces():
        shapes.bind(prefix, namespace)

    for triple in to_canonical_graph(shapes_original):
        shapes.add(triple)

    print("\nRunning SHACL validation...")

    validation_start = perf_counter()

    conforms, report, report_text = validate(
        data_graph=data,
        shacl_graph=shapes,
        inference=args.inference,
        allow_warnings=False,
        allow_infos=False,
        abort_on_first=False
    )

    validation_seconds = perf_counter() - validation_start

    if not isinstance(report, Graph):
        raise RuntimeError(str(report))

    for prefix, namespace in shapes.namespaces():
        report.bind(prefix, namespace)

    for prefix, namespace in data.namespaces():
        report.bind(prefix, namespace)

    report.serialize(
        destination=output / "validation-report.ttl",
        format="turtle"
    )

    (output / "validation-report.txt").write_text(
        report_text,
        encoding="utf-8"
    )

    def display(term):
        if term is None:
            return ""

        return term.n3(report.namespace_manager)

    results = []

    for result in report.subjects(
        RDF.type, SH.ValidationResult
    ):

        messages = sorted(
            str(message)
            for message in report.objects(
                result, SH.resultMessage
            )
        )

        results.append({
            "result": display(result),
            "severity": display(
                report.value(result, SH.resultSeverity)
            ),
            "focus_node": display(
                report.value(result, SH.focusNode)
            ),
            "value": display(
                report.value(result, SH.value)
            ),
            "path": display(
                report.value(result, SH.resultPath)
            ),
            "source_shape": display(
                report.value(result, SH.sourceShape)
            ),
            "constraint_component": display(
                report.value(
                    result,
                    SH.sourceConstraintComponent
                )
            ),
            "message": "; ".join(messages)
        })

    results.sort(
        key=lambda row: (
            row["severity"],
            row["source_shape"],
            row["constraint_component"],
            row["focus_node"]
        )
    )

    result_fields = [
        "result",
        "severity",
        "focus_node",
        "value",
        "path",
        "source_shape",
        "constraint_component",
        "message"
    ]

    write_csv(
        output / "results.csv",
        results,
        result_fields
    )

    severity_counts = Counter(
        report.objects(
            None, SH.resultSeverity
        )
    )

    groups = Counter(
        (
            row["severity"],
            row["source_shape"],
            row["constraint_component"],
            row["path"]
        )
        for row in results
    )

    summary = []

    for key, count in groups.most_common():

        severity, shape, component, path = key

        focus_nodes = {
            row["focus_node"]
            for row in results
            if (
                row["severity"],
                row["source_shape"],
                row["constraint_component"],
                row["path"]
            ) == key
            and row["focus_node"]
        }

        summary.append({
            "severity": severity,
            "source_shape": shape,
            "constraint_component": component,
            "path": path,
            "result_count": count,
            "distinct_focus_nodes": len(focus_nodes)
        })

    write_csv(
        output / "summary.csv",
        summary,
        [
            "severity",
            "source_shape",
            "constraint_component",
            "path",
            "result_count",
            "distinct_focus_nodes"
        ]
    )

    def count_explicit_type(rdf_class):
        return len(
            set(data.subjects(RDF.type, rdf_class))
        )

    metadata = {
        "dataset": str(dataset),
        "dataset_sha256": sha256(dataset),
        "shapes": str(shapes_file),
        "shapes_sha256": sha256(shapes_file),
        "validation_date_utc": timestamp.isoformat(),
        "inference": args.inference,
        "allow_warnings": False,
        "allow_infos": False,
        "conforms": bool(conforms),
        "rdf_triples": len(data),
        "explicit_lexical_entries": count_explicit_type(
            ONTOLEX.LexicalEntry
        ),
        "explicit_forms": count_explicit_type(
            ONTOLEX.Form
        ),
        "explicit_senses": count_explicit_type(
            ONTOLEX.LexicalSense
        ),
        "explicit_lexical_concepts": count_explicit_type(
            ONTOLEX.LexicalConcept
        ),
        "explicit_lexicons": count_explicit_type(
            LIME.Lexicon
        ),
        "validation_results": len(results),
        "violations": severity_counts[SH.Violation],
        "warnings": severity_counts[SH.Warning],
        "infos": severity_counts[SH.Info],
        "distinct_focus_nodes": len({
            row["focus_node"]
            for row in results
            if row["focus_node"]
        }),
        "loading_seconds": round(load_seconds, 3),
        "validation_seconds": round(validation_seconds, 3),
        "software_versions": {
            "rdflib": version("rdflib"),
            "pyshacl": version("pyshacl")
        }
    }

    (output / "metadata.json").write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    print("\nValidation results")
    print("------------------")
    print(f"Conforms: {conforms}")
    print(f"Violations: {metadata['violations']}")
    print(f"Warnings: {metadata['warnings']}")
    print(f"Information results: {metadata['infos']}")
    print(
        "Distinct affected resources: "
        f"{metadata['distinct_focus_nodes']}"
    )
    print(
        "Validation time: "
        f"{validation_seconds:.3f} seconds"
    )
    print(f"\nReports saved to: {output}")


if __name__ == "__main__":
    main()
