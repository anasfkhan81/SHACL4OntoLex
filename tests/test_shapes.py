from pathlib import Path

from rdflib import Graph
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]
SHAPES = ROOT / "shapes" / "ontolex-shapes.ttl"


def test_shapes_file_exists():
    """Check that the consolidated shapes file exists."""
    assert SHAPES.is_file()


def test_turtle_syntax():
    """Check that the shapes constitute a valid RDF graph."""
    graph = Graph()
    graph.parse(SHAPES, format="turtle")
    assert len(graph) > 0


def test_meta_shacl():
    """Check that the shapes conform to the SHACL specification."""
    conforms, _, report = validate(
        data_graph=Graph(),
        shacl_graph=str(SHAPES),
        meta_shacl=True,
        inference="none"
    )

    assert conforms, report
