"""Shared helpers so these suites run under both pytest and unittest.

CI runs ``python -m unittest discover -s backend/tests`` with only
``backend/requirements.txt`` installed, so the suites must not import pytest
(it lives in requirements-dev.txt for local use). The ``pytest`` shim below
provides the one pytest API the suites use, and ``load_tests_for`` exposes the
plain ``test_*`` functions to unittest discovery, which otherwise only finds
``TestCase`` subclasses and would silently skip them.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class _Raises:
    def __init__(self, expected):
        self.expected = expected
        self.value = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            raise AssertionError(f"DID NOT RAISE {self.expected!r}")
        if issubclass(exc_type, self.expected):
            self.value = exc
            return True
        return False


class _PytestShim:
    raises = staticmethod(_Raises)


pytest = _PytestShim()


def load_tests_for(namespace):
    def load_tests(loader, tests, pattern):
        suite = unittest.TestSuite()
        for name in sorted(namespace):
            fn = namespace[name]
            if name.startswith("test_") and callable(fn):
                suite.addTest(unittest.FunctionTestCase(fn))
        return suite

    return load_tests
