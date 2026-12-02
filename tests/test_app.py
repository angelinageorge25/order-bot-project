
import os
from graph import graph


def test_csv_file_exists():
    assert os.path.exists("tests/test.csv")


def test_csv_file_not_empty():
    assert os.path.getsize("tests/test.csv") > 0


def test_graph_import():
    assert graph is not None
