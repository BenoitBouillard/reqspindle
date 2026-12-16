"""Built-in M2 catalogue and policy domains."""

from dataclasses import dataclass

from .report import FEDERATION_MESSAGES, MESSAGES

STATUSES = ("draft", "in_review", "approved", "obsolete")
HYGIENE = "WAIVER_UNUSED"
TEST_COVERAGE = "REQUIREMENT_WITHOUT_TEST_COVERAGE"
OBSOLETE_REFERENCE = "ACTIVE_ARTIFACT_REFERENCES_OBSOLETE"


@dataclass(frozen=True)
class Rule:
    code: str
    category: str
    unit: str
    applicability: str
    description: str
    defaults: tuple
    context: tuple = ()
    candidate_type: str | None = None
    direction: str | None = None
    kinds: tuple = ()

    def settings(self, overrides):
        by_status = overrides.get("by_status", {})
        rows = []
        for status, default in self.defaults:
            if status in by_status:
                origin, severity = "status", by_status[status]
            elif "severity" in overrides:
                origin, severity = "global", overrides["severity"]
            else:
                origin, severity = "built_in", default
            rows.append({
                "status": status, "origin": origin, "severity": severity,
                "bypass_context": bool(self.context) and origin != "built_in" and severity != "off",
            })
        return rows

    @property
    def activation(self):
        if not self.context:
            return "None."
        return "At least one non-obsolete artifact of these types: " + ", ".join(self.context)

    def metadata(self):
        waivable = self.category in ("completeness", "lifecycle")
        return {
            "code": self.code, "category": self.category, "unit": self.unit,
            "title": self.code.replace("_", " ").capitalize(),
            "description": self.description, "intrinsic_applicability": self.applicability,
            "contextual_activation": self.activation,
            "defaults": self.settings({}),
            "configurable": self.category not in ("integrity", "document"),
            "by_status": waivable, "waivable": waivable,
        }


INTEGRITY = {
    "project": ("CONFIG_MISSING", "CONFIG_INVALID", "CONFIG_VERSION_UNSUPPORTED",
                "SOURCE_COUNT_UNSUPPORTED", "PATH_UNSAFE", "NO_ARTIFACTS",
                "INPUT_COUNT_LIMIT", "INPUT_TOTAL_LIMIT"),
    "file": ("INPUT_ENCODING_INVALID", "YAML_INVALID", "MARKDOWN_INVALID",
             "ARTIFACT_VERSION_UNSUPPORTED", "INPUT_FILE_LIMIT", "INPUT_DEPTH_LIMIT"),
    "artifact": ("ARTIFACT_SCHEMA_INVALID", "ARTIFACT_TYPE_UNKNOWN", "ARTIFACT_ID_INVALID",
                 "NAMESPACE_NOT_ALLOWED", "DUPLICATE_ID"),
    "relationship": ("RELATION_TYPE_UNKNOWN", "RELATION_ENDPOINT_INVALID",
                     "RELATION_TARGET_MISSING", "RELATION_TARGET_AMBIGUOUS",
                     "RELATION_TARGET_INVALID", "RELATION_SELF_LINK",
                     "RELATION_DUPLICATE", "RELATION_CARDINALITY_INVALID"),
    "group": ("DECOMPOSITION_CYCLE",),
}


def completeness(code, kind, direction, kinds, context, enabled=True):
    article = "An" if kind in ("actor", "interface") else "A"
    description = f"{article} {kind} needs a direct {direction} link ({', '.join(kinds)}) to a non-obsolete artifact."
    levels = ("off", "warning", "warning", "off") if enabled else ("off",) * 4
    return Rule(code, "completeness", "artifact", f"All {kind} artifacts.", description,
                tuple(zip(STATUSES, levels)), context, kind, direction, kinds)


def lifecycle(code, kind, severity):
    if kind is None:
        return Rule(code, "lifecycle", "relationship", "Any edge from a non-obsolete source.",
                    "A non-obsolete artifact references an obsolete artifact.",
                    tuple((status, severity) for status in STATUSES[:-1]))
    return Rule(code, "lifecycle", "relationship",
                f"A {kind} edge from an approved requirement to a non-obsolete target.",
                f"An approved requirement has a {kind} edge to a draft or in-review artifact.",
                (("approved", severity),), kinds=(kind,))


MESSAGES["DECOMPOSITION_CYCLE"] = "Requirements form a decomposition cycle."
POLICIES = tuple(sorted((
    completeness("ACTOR_UNUSED", "actor", "incoming", ("involves",), ("use_case",)),
    completeness("USE_CASE_WITHOUT_ACTOR", "use_case", "outgoing", ("involves",), ("actor",)),
    completeness("USE_CASE_WITHOUT_REQUIREMENT", "use_case", "incoming", ("addresses",), ("requirement",)),
    completeness("REQUIREMENT_WITHOUT_ORIGIN", "requirement", "outgoing", ("addresses", "derives_from"), ("use_case",)),
    completeness("REQUIREMENT_WITHOUT_ALLOCATION", "requirement", "outgoing", ("allocated_to",), ("component", "interface")),
    completeness("COMPONENT_UNUSED", "component", "incoming", ("allocated_to", "connects"), ("requirement", "interface"), False),
    completeness("INTERFACE_WITHOUT_COMPONENT", "interface", "outgoing", ("connects",), ("component",)),
    completeness("INTERFACE_WITHOUT_REQUIREMENT", "interface", "incoming", ("allocated_to",), ("requirement",), False),
    completeness("RISK_WITHOUT_MITIGATION", "risk", "incoming", ("mitigates",), ("requirement",), False),
    completeness("DECISION_WITHOUT_SUBJECT", "decision", "outgoing", ("documents",), ("requirement", "component", "interface"), False),
    Rule(TEST_COVERAGE, "completeness", "artifact", "Approved requirements only.",
         "An approved requirement lacks an approved directly verifying test.",
         (("approved", "warning"),), ("test_case",), "requirement"),
    lifecycle(OBSOLETE_REFERENCE, None, "warning"),
    lifecycle("APPROVED_REQUIREMENT_FROM_UNAPPROVED", "derives_from", "warning"),
    lifecycle("APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION", "allocated_to", "off"),
    lifecycle("APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE", "addresses", "warning"),
    Rule(HYGIENE, "waiver", "waiver", "All declared waivers.",
         "The declared waiver did not match a violation.", ((None, "warning"),)),
), key=lambda rule: rule.code))
MESSAGES.update((rule.code, rule.description) for rule in POLICIES)


DOCUMENT_RULES = (
    ("DOCUMENT_REFERENCE_INVALID",
     "Fixed document check: a declared reference is invalid, outside its source, unsafe, "
     "missing, over a limit or not UTF-8 without a BOM."),
    ("DOCUMENT_SECTION_MISSING",
     "Fixed document check: a declared fragment matches no heading of an available document."),
)


def catalogue(*, federated=False, documents=False):
    invariants = [
        Rule(code, "integrity", unit,
             "Maximal cyclic groups of requirements connected by derives_from."
             if unit == "group" else "Historical reports only (inactive)."
             if code == "NO_ARTIFACTS" else f"Mandatory {unit} integrity check.",
             "Historically reported when no eligible artifacts were found."
             if code == "NO_ARTIFACTS" else MESSAGES[code], ((None, "error"),))
        for unit, codes in INTEGRITY.items() for code in codes
    ]
    if federated:
        invariants.extend(
            Rule(code, "integrity", "project", "Mandatory project integrity check.",
                 message, ((None, "error"),))
            for code, message in FEDERATION_MESSAGES.items()
        )
    if documents:
        invariants.extend(
            Rule(code, "document", "artifact", "Every declared document reference.",
                 description, ((None, "warning"),))
            for code, description in DOCUMENT_RULES
        )
    return [rule.metadata() for rule in sorted((*invariants, *POLICIES), key=lambda rule: rule.code)]


def effective_settings(overrides):
    return [{"rule": rule.code, "settings": rule.settings(overrides.get(rule.code, {})),
             "intrinsic_applicability": rule.applicability, "contextual_activation": rule.activation}
            for rule in POLICIES]
