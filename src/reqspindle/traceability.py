"""Matrix selection and staged, complete delivery from one evaluation snapshot."""

from collections import defaultdict
import csv
from importlib.metadata import version
from itertools import zip_longest
from pathlib import Path
import re
from tempfile import TemporaryFile, gettempdir
from unicodedata import category

from .coverage import aggregate, ratio
from .engine import validate_project
from .report import render_json
from .schema import TYPES, portal_schema, validator
from .transport import write_all

TEST_MATRIX = "requirement-to-test"
ALLOCATION_MATRIX = "requirement-to-allocation"
ID_TYPES = ("actor", "use_case", "requirement", "component", "interface", "test_case", "risk", "decision")
SOURCE_MATRIX = "source-verification"
FACETS = ("namespace", "milestone", "tag", "allocated_to", "addresses")
CSV_HEADER = (
    "record_kind", "metadata", "requirement_id", "requirement_title", "requirement_status",
    "assessed", "direct_covered", "descendant_covered", "descendant_assessed",
    "descendant_percent", "target_count", "target_visibility", "target_id", "target_title",
    "target_type", "target_status", "target_method", "target_level", "target_eligible",
)
EXPORT_SCHEMA = validator(portal_schema("traceability-0.1"))
UNICODE_SPACE = frozenset("\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004"
                          "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000")
END = object()


def identity_is(value, kinds):
    return any(re.fullmatch(TYPES[kind], value) for kind in kinds)


def cli_scope(options):
    identity = options.id
    if (identity is not None and not identity_is(identity, ID_TYPES)
            or options.include_descendants and identity is None):
        raise ValueError("Select a canonical supported ID before expanding descendants.")
    predicates = (
        lambda value: re.fullmatch(r"[A-Z][A-Z0-9]*", value),
        lambda value: re.fullmatch(r"M[1-9][0-9]*", value),
        lambda value: value.strip() and not any(category(ch) == "Cs" for ch in value),
        lambda value: identity_is(value, ("component", "interface")),
        lambda value: identity_is(value, ("use_case",)),
    )
    population = {}
    for facet, accepts in zip(FACETS, predicates, strict=True):
        values = getattr(options, facet) or ()
        if not all(map(accepts, values)):
            raise ValueError(f"Invalid value for --{facet.replace('_', '-')}.")
        population[facet] = sorted(set(values))
    return {
        "kind": "filtered" if identity is not None or any(population.values()) else "complete",
        "id": identity, "include_descendants": bool(options.include_descendants),
        "population": population,
        "rows": {"status": [], "coverage": [], "search": None},
        "targets": {"status": [], "method": [], "level": [], "id": [], "type": []},
    }


class Matrix:
    def __init__(self, snapshot, matrix, scope):
        self.graph = snapshot.graph
        self.facts = snapshot.coverage
        self.matrix = matrix
        self.scope = scope
        self.records = {entry["record"]["id"]: entry["record"] for entry in self.graph["artifacts"]}
        self.owners = {entry["record"]["id"]: entry["location"]["source"] for entry in self.graph["artifacts"]}
        self.selected_owners = set(scope.get("sources", ()))
        self.facets = {key: set(values) for key, values in scope["population"].items()}

    def incoming(self, identity, relation):
        for ref in self.graph["incoming"][identity]:
            source = self.records[ref["source"]]
            if source["relationships"][ref["edge_index"]]["type"] == relation:
                yield source["id"]

    def outgoing(self, identity, relation):
        return (edge["target"] for edge in self.records[identity].get("relationships", ())
                if edge["type"] == relation)

    def seeds(self, identity):
        kind = self.records[identity]["type"]
        match kind:
            case "requirement":
                yield identity
            case "actor":
                for use_case in self.incoming(identity, "involves"):
                    yield from self.incoming(use_case, "addresses")
            case "use_case":
                yield from self.incoming(identity, "addresses")
            case "component" | "interface":
                yield from self.incoming(identity, "allocated_to")
            case "risk":
                yield from self.incoming(identity, "mitigates")
            case "test_case":
                yield from self.outgoing(identity, "verifies")
            case "decision":
                yield from (target for target in self.outgoing(identity, "documents") if target in self.facts)

    def matches(self, identity):
        record = self.records[identity]
        facets = self.facets
        return (
            (not self.selected_owners or self.owners[identity] in self.selected_owners)
            and (not facets["namespace"] or identity.split("-", 1)[0] in facets["namespace"])
            and (not facets["milestone"] or record.get("milestone") in facets["milestone"])
            and (not facets["tag"] or not facets["tag"].isdisjoint(record.get("tags", ())))
            and (not facets["allocated_to"] or not facets["allocated_to"].isdisjoint(
                self.outgoing(identity, "allocated_to")))
            and (not facets["addresses"] or not facets["addresses"].isdisjoint(
                self.outgoing(identity, "addresses")))
        )

    def selected(self):
        identity = self.scope["id"]
        candidates = self.facts
        if identity is not None:
            candidates = set(self.seeds(identity))
            if self.scope["include_descendants"]:
                pending = list(candidates)
                while pending:
                    for child in self.incoming(pending.pop(), "derives_from"):
                        if child not in candidates:
                            candidates.add(child)
                            pending.append(child)
        return tuple(sorted(identity for identity in candidates if self.matches(identity)))

    def expected_population(self):
        """Reconstruct selected row identities from independently oriented graph edges."""
        root = self.scope["id"]
        if root is None:
            candidates = self.facts
        else:
            inverse = defaultdict(list)
            seeds = defaultdict(list)
            for identity, record in self.records.items():
                if identity in self.facts:
                    seeds[identity].append(identity)
                for edge in record.get("relationships", ()):
                    target = edge["target"]
                    match edge["type"]:
                        case "addresses" | "involves" | "allocated_to" | "mitigates":
                            seeds[target].append(identity)
                        case "verifies" | "documents" if target in self.facts:
                            seeds[identity].append(target)
                        case "derives_from":
                            inverse[target].append(identity)
            candidates = set(seeds[root])
            if self.records[root]["type"] == "actor":
                candidates = {identity for use_case in candidates for identity in seeds[use_case]}
            if self.scope["include_descendants"]:
                queue = list(candidates)
                for parent in queue:
                    for child in inverse[parent]:
                        if child not in candidates:
                            candidates.add(child)
                            queue.append(child)
        for identity in self.facts:
            if identity not in candidates or (self.selected_owners and self.owners[identity] not in self.selected_owners):
                continue
            record = self.records[identity]
            facets = self.facets
            values = {
                "namespace": (identity.partition("-")[0],),
                "milestone": (record.get("milestone"),),
                "tag": record.get("tags", ()),
                "allocated_to": [], "addresses": [],
            }
            for edge in record.get("relationships", ()):
                if edge["type"] in ("allocated_to", "addresses"):
                    values[edge["type"]].append(edge["target"])
            if all(not wanted or not wanted.isdisjoint(values[key]) for key, wanted in facets.items()):
                yield identity

    def row(self, identity, count):
        record, fact = self.records[identity], self.facts[identity]
        return {
            "id": identity, "title": record["title"], "status": record["status"],
            "assessed": fact.assessed, "direct_covered": bool(fact.mask),
            "descendant_coverage": ratio(*fact.descendants), "target_count": count,
        }

    def target(self, identity, eligible):
        record = self.records[identity]
        return {"id": identity, "title": record["title"], "type": record["type"],
                "status": record["status"], "method": record.get("method"),
                "level": record.get("level"), "eligible": eligible}

    def rows(self, selected):
        for identity in selected:
            if self.matrix == TEST_MATRIX:
                links = self.facts[identity].tests
                yield self.row(identity, len(links)), (self.target(test, flag) for test, flag in links)
            else:
                count = sum(1 for _ in self.outgoing(identity, "allocated_to"))
                yield self.row(identity, count), (
                    self.target(target, None) for target in self.outgoing(identity, "allocated_to")
                )

    def expected(self):
        def test_targets(identity):
            for target in self.incoming(identity, "verifies"):
                yield self.target(target, self.records[target]["status"] == "approved")

        for identity in self.expected_population():
            if self.matrix == TEST_MATRIX:
                count = sum(1 for _ in self.incoming(identity, "verifies"))
                yield self.row(identity, count), test_targets(identity)
            else:
                edges = self.records[identity].get("relationships", ())
                count = sum(edge["type"] == "allocated_to" for edge in edges)
                yield self.row(identity, count), (
                    self.target(edge["target"], None) for edge in edges if edge["type"] == "allocated_to"
                )


def checked_rows(rows, expected):
    prior = ""
    for actual, authority in zip_longest(rows, expected, fillvalue=END):
        if actual is END or authority is END or actual[0] != authority[0]:
            raise ValueError("Incomplete matrix row population")
        row, targets = actual
        if row["id"] <= prior:
            raise ValueError("Unordered matrix row")
        prior = row["id"]

        def checked(targets, reference, total):
            previous = ""
            count = 0
            for target, wanted in zip_longest(targets, reference, fillvalue=END):
                if target is END or wanted is END or target != wanted or target["id"] <= previous:
                    raise ValueError("Incomplete or inconsistent matrix target population")
                previous = target["id"]
                count += 1
                yield target
            if count > total:
                raise ValueError("Matrix target count exceeds direct population")

        verified = checked(targets, authority[1], row["target_count"])
        yield row, verified
        if next(verified, END) is not END:
            raise ValueError("Incomplete matrix target serialization")


def compact(value):
    return render_json(value)[:-1]


def guarded_title(text):
    for char in text:
        if char not in UNICODE_SPACE and category(char) != "Cc":
            marker = char in "=+-@"
            break
    else:
        marker = False
    if text and (text[0] == "'" or category(text[0]) == "Cc" or marker):
        return "'" + text
    return text


def visible(text):
    return "".join(char if category(char) not in {"Cc", "Cf", "Zl", "Zp"}
                   else f"\\u{ord(char):04x}" for char in text)


def display_percent(value):
    return "not applicable" if value is None else value + "%"


def write_matrix(spool, metadata, rows, fmt, show_coverage):
    put = spool.write
    if fmt == "json":
        put(b"{")
        for index, key in enumerate(sorted((*metadata, "requirements"))):
            if index:
                put(b",")
            put(compact(key) + b":")
            if key != "requirements":
                put(compact(metadata[key]))
                continue
            put(b"[")
            for row_index, (row, targets) in enumerate(rows):
                if row_index:
                    put(b",")
                put(b"{")
                for field_index, field in enumerate(sorted((*row, "targets"))):
                    if field_index:
                        put(b",")
                    put(compact(field) + b":")
                    if field != "targets":
                        put(compact(row[field]))
                        continue
                    put(b"[")
                    for target_index, target in enumerate(targets):
                        if target_index:
                            put(b",")
                        put(compact(target))
                    put(b"]")
                put(b"}")
            put(b"]")
        put(b"}\n")
        return

    if fmt == "csv":
        class Encoder:
            def write(self, text):
                return put(text.encode("utf-8"))

        csv_row = csv.writer(Encoder(), quoting=csv.QUOTE_ALL, lineterminator="\n").writerow
        csv_row(CSV_HEADER)
        csv_row(["metadata", compact(metadata).decode("utf-8"), *([""] * 17)])
        for row, targets in rows:
            ratio_row = row["descendant_coverage"]
            fields = [
                "relationship", "", row["id"], guarded_title(row["title"]), row["status"],
                str(row["assessed"]).lower(), str(row["direct_covered"]).lower(),
                ratio_row["covered"], ratio_row["assessed"], ratio_row["percent"], row["target_count"],
            ]
            found = False
            for target in targets:
                found = True
                csv_row([*fields, "visible", target["id"], guarded_title(target["title"]),
                         target["type"], target["status"], target["method"], target["level"],
                         None if target["eligible"] is None else str(target["eligible"]).lower()])
            if not found:
                csv_row([*fields, "hidden" if row["target_count"] else "absent", *([""] * 7)])
        return

    def line(text):
        put((visible(text) + "\n").encode("utf-8"))

    line(f'{metadata["matrix"]} | {metadata["project"]}')
    line("Scope " + compact(metadata["scope"]).decode("utf-8"))
    if show_coverage:
        for label in ("global", "scoped"):
            coverage = metadata[label + "_coverage"]
            line(f'{label.capitalize()} coverage {coverage["covered"]}/{coverage["assessed"]} '
                 f'({display_percent(coverage["percent"])})')
    found_row = False
    for row, targets in rows:
        found_row = True
        desc = row["descendant_coverage"]
        direct = "covered" if row["direct_covered"] else "uncovered"
        membership = "assessed" if row["assessed"] else "excluded"
        line(f'{row["id"]} {row["title"]} [{row["status"]}] | direct {direct} ({membership}) | '
             f'descendants {desc["covered"]}/{desc["assessed"]} ({display_percent(desc["percent"])})')
        found = False
        for target in targets:
            found = True
            method = "" if target["method"] is None else (
                f' {target["method"]}/{target["level"]} '
                f'{"eligible" if target["eligible"] else "ineligible"}'
            )
            line(f'  {target["id"]} {target["title"]} [{target["type"]}, {target["status"]}]{method}')
        if not found:
            line("  All targets hidden." if row["target_count"] else "  No direct targets.")
    if not found_row:
        line("No requirements in this scope.")


def deliver_matrix(snapshot, project, scope, matrix, fmt, show_coverage, write):
    selected = matrix.selected()
    metadata = {
        "traceability_version": "0.1", "tool_version": version("reqspindle"),
        "project": snapshot.configuration.project, "matrix": matrix.matrix,
        "sources": [snapshot.provenance], "scope": scope,
        "global_coverage": aggregate(matrix.facts.values()),
        "scoped_coverage": aggregate(matrix.facts[identity] for identity in selected),
    }
    EXPORT_SCHEMA.validate({**metadata, "requirements": []})
    directory = Path(gettempdir()).resolve(strict=True)
    if directory.is_relative_to(project.resolve(strict=True)):
        raise ValueError("Spool directory is inside the project")
    with TemporaryFile(dir=directory) as spool:
        rows = checked_rows(matrix.rows(selected), matrix.expected())
        # Recheck exhaustion even if a writer accidentally omits the final row.
        write_matrix(spool, metadata, rows, fmt, show_coverage)
        if next(rows, END) is not END:
            raise ValueError("Incomplete matrix serialization")
        spool.flush()
        spool.seek(0)
        while chunk := spool.read(1024 * 1024):
            write_all(write, chunk)


def command(options, scope, write, error):
    from .engine import SourceSelectionError

    project = options.project or Path(".")
    try:
        sources = getattr(options, "source", None) or ()
        selected = validate_project(project, sources) if sources else validate_project(project)
        snapshot, cleanup_failed = selected
        if snapshot.federation is not None and not cleanup_failed:
            from .federated_trace import deliver_query

            return deliver_query(snapshot, options, scope, project, write, error)
        if options.matrix == SOURCE_MATRIX and not cleanup_failed and snapshot.configuration is not None:
            error("Select a federated project or source for the source-verification matrix.")
            return 2
        if cleanup_failed or snapshot.operational:
            error("Traceability could not complete project evaluation.")
            return 2
        if snapshot.coverage is None:
            error("Traceability requires a complete valid engineering graph.")
            return 1
        matrix = Matrix(snapshot, options.matrix or TEST_MATRIX, scope)
        if scope["id"] is not None and scope["id"] not in matrix.records:
            error("Selected artifact was not found.")
            return 1
        deliver_matrix(snapshot, project, scope, matrix, options.format or "text",
                       options.coverage, write)
    except SourceSelectionError as exc:
        error(str(exc))
        return 2
    except Exception:
        error("Traceability output could not be delivered.")
        return 2
    return 0
