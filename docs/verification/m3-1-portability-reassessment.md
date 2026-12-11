# M3.1 portability reassessment

On 2026-12-11, reassessed RSP-TST-133 and RSP-TST-134 against the owner-approved criteria in `a9f6f52825eebc19570bd1c465c788f5f58ed6fb`, already integrated into `work-m3.1`. Reused the dependency and code inspection from the [I7 verification report](m3-1-i7.md) and checked that the product Python sources and dependency declarations remained identical between the inspected implementation `1e25444` and reassessment baseline `890aed8`. The original findings remain historical observations.

## RSP-TST-133 verifies RSP-REQ-165

**Pass by inspection under the revised criteria.** The declared and resolved packages favor portable dependencies. The pure-Python RFC validators, mdurl, markdown-it-py and jsonschema-specifications have incomplete explicit interpreter coverage in the inspected release metadata. The gaps affect claims for Python 3.11–3.14 on Linux, macOS and Windows. In particular, markdown-it-py and jsonschema-specifications list Python through 3.13, while the RFC validators and mdurl stop earlier. MarkupSafe, Pillow, PyYAML and rpds-py also ship native artifacts. Availability of a suitable native wheel outside the observed macOS environment depends on the platform, architecture and interpreter tag. An uncovered target may need a source build and its build prerequisites.

The inspection established no dependency incompatibility. The owner accepted these documented uncertainties for M3.1. The observed installed-wheel results apply to the resolved dependency set on macOS arm64 with Python 3.11.7. [Dependency evidence and upstream sources](m3-1-i7.md#portability-findings)

## RSP-TST-134 verifies RSP-REQ-166

**Pass by inspection under the revised criteria.** All 34 product Python modules parsed with the Python 3.11 grammar in the existing evidence, and Git calls use argument lists. The platform-specific operations serve the following purposes.

| Operation | Rationale and limits |
| --- | --- |
| Source collection and Git projection | Windows uses guarded native handles and checks for reparse points to pin and inspect source entries. Linux and macOS use descriptor-relative traversal with no-follow flags. Git projection uses platform-appropriate symlink lookup and Git file-mode handling. These branches preserve the read-only source boundary. |
| Engineering command output | Windows selects binary stdout mode to preserve the same byte-level output contract. Linux and macOS write the bytes directly. |
| Portal generation and output verification | The Linux/macOS writer uses protected directory descriptors, exclusive creation and overlap-aware locks to preserve confinement and prevent concurrent writers from overwriting output. macOS uses full sync for the staged file. Windows has no supported portal writer, so generate on Linux or macOS and serve the resulting static files over HTTP for consultation. |

The approved exceptions and Windows limitation are recorded in the [owner decision](../planning/m3-1-portal-ux.md#approved-portability-disposition) and [README](../../README.md#build-and-consult-the-m3-portal). No additional platform execution formed part of either reassessment.
