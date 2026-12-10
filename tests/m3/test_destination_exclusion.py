"""RSP-TST-059 independent Git and potential source-overlap proof."""

import pytest

from conftest import commit, git

from reqspindle.configuration import configuration
from reqspindle.filesystem import open_directory
from reqspindle.portal.destination import UnsafeDestination, prove_project_exclusion


def test_output_requires_an_ignored_directory_and_no_tracked_entries(project_factory):
    project = project_factory()
    (project / ".gitignore").write_text("build/\nreview/*.html\n", encoding="utf-8")
    commit(project)
    with open_directory(project) as directory:
        engineering = configuration(directory)
        prove_project_exclusion(directory, ("build/portal", "build/reserved-stage"), engineering, ())
        with pytest.raises(UnsafeDestination, match="ignored directory"):
            prove_project_exclusion(directory, ("review",), engineering, ())
    output = project / "build" / "portal"
    output.mkdir(parents=True)
    (output / "tracked.html").write_text("tracked", encoding="utf-8")
    git(project, "add", "-f", "build/portal/tracked.html")
    commit(project)
    with open_directory(project) as directory:
        with pytest.raises(UnsafeDestination, match="ignored directory"):
            prove_project_exclusion(directory, ("build/portal",), engineering, ())


def test_possible_authored_overlap_and_unqualified_context_fail_first(project_factory):
    project = project_factory(initialize=False)
    with open_directory(project) as directory:
        engineering = configuration(directory)
        with pytest.raises(UnsafeDestination, match="overlap authored"):
            prove_project_exclusion(directory, ("artifacts",), engineering, ())
        with pytest.raises(UnsafeDestination, match="overlap authored"):
            prove_project_exclusion(directory, ("media",), engineering, (("media", "*.png"),))
        with pytest.raises(UnsafeDestination, match="engineering context"):
            prove_project_exclusion(directory, ("build",), None, ())
