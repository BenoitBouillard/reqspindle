# M1 executable test transition inventory

Collected from the installed M1 wheel at `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`. IDs in dispositions refer to approved RSP-TST procedures. Every listed case remains in the historical suite.

| Historical node ID | M1 verifies procedure | Planned M2 disposition |
| --- | --- | --- |
| `tests/acceptance/test_cli.py::test_normative_installed_reports[success-0]` | RSP-TST-001, RSP-TST-009 | Historical goldens; 028,030,032 cover 0.2 |
| `tests/acceptance/test_cli.py::test_normative_installed_reports[invalid-1]` | RSP-TST-001, RSP-TST-009 | Historical goldens; 028,030,032 cover 0.2 |
| `tests/acceptance/test_cli.py::test_normative_installed_reports[failure-2]` | RSP-TST-001, RSP-TST-009 | Historical goldens; 028,030,032 cover 0.2 |
| `tests/acceptance/test_cli.py::test_defaults_and_usage` | RSP-TST-001, RSP-TST-009 | Adapt command vocabulary; 020,021 cover new commands |
| `tests/acceptance/test_cli.py::test_deterministic_reports` | RSP-TST-010 | Adapt envelope; 033 covers all commands |
| `tests/acceptance/test_cli.py::test_all_types_have_no_future_policy` | RSP-TST-013 | Preserve vocabulary; 024 supersedes cycle acceptance |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[missing-CONFIG_MISSING-1]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[malformed-YAML_INVALID-1]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[version-CONFIG_VERSION_UNSUPPORTED-1]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[foreign-CONFIG_INVALID-1]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[invalid-CONFIG_INVALID-1]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[git-GIT_UNAVAILABLE-2]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[root-GIT_ROOT_INVALID-2]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_config_and_git_failure_codes[api-SOURCE_COUNT_UNSUPPORTED-1]` | RSP-TST-016, RSP-TST-017 | Adapt version and identity; 021,030 cover successor |
| `tests/acceptance/test_cli.py::test_evidence_and_remote_are_inert` | RSP-TST-018 | Adapt envelope; 021,032 cover access boundaries |
| `tests/integration/test_local_input.py::test_discovery_eligibility_and_unique_paths` | RSP-TST-002, RSP-TST-011 | Adapt envelope |
| `tests/integration/test_local_input.py::test_duplicates_aggregate_invalid_sibling` | RSP-TST-005 | Adapt; 031,032 cover clipping |
| `tests/integration/test_local_input.py::test_reverse_lookup_fan_in_with_isolated_artifact` | RSP-TST-007 | Adapt envelope |
| `tests/integration/test_local_input.py::test_dirty_and_detached_head` | RSP-TST-008 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[/tmp/*.yaml]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[../*.md]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[C:/artifact.yaml]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[a\\\\b]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[NUL.yaml]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[artifacts/**/*.yaml]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_unsafe_includes[artifacts/a?.yaml]` | RSP-TST-011, RSP-TST-016 | Adapt envelope |
| `tests/integration/test_local_input.py::test_refuse_symlinks[file]` | RSP-TST-011 | Adapt envelope |
| `tests/integration/test_local_input.py::test_refuse_symlinks[dir]` | RSP-TST-011 | Adapt envelope |
| `tests/integration/test_local_input.py::test_refuse_symlinks[config]` | RSP-TST-011 | Adapt envelope |
| `tests/integration/test_local_input.py::test_windows_junction` | RSP-TST-011 | Adapt envelope; Windows only |
| `tests/integration/test_local_input.py::test_fifo_is_never_opened` | RSP-TST-011 | Adapt envelope; POSIX only |
| `tests/integration/test_local_input.py::test_nested_git_root_is_rejected` | RSP-TST-017 | Adapt envelope |
| `tests/integration/test_local_input.py::test_safe_git_configuration_and_readonly_snapshot` | RSP-TST-017, RSP-TST-018 | Adapt envelope |
| `tests/integration/test_local_input.py::test_alternate_object_store_fails_closed` | RSP-TST-017, RSP-TST-018 | Adapt envelope |
| `tests/integration/test_local_input.py::test_limit_boundaries_and_partial_counts` | RSP-TST-015 | Adapt counts; 032 covers retained facts |
| `tests/integration/test_local_input.py::test_overflow_preserves_diagnostic_order` | RSP-TST-015 | Historical marker; superseded by 029,031,032 |
| `tests/integration/test_local_input.py::test_unreadable_inputs[reqspindle.yaml]` | RSP-TST-011, RSP-TST-016, RSP-TST-017 | Adapt envelope; requires enforced POSIX mode bits |
| `tests/integration/test_local_input.py::test_unreadable_inputs[artifacts/health-check.md]` | RSP-TST-011, RSP-TST-016, RSP-TST-017 | Adapt envelope; requires enforced POSIX mode bits |
| `tests/integration/test_local_input.py::test_git_excludes_are_not_ambient` | RSP-TST-002, RSP-TST-018 | Adapt envelope |
| `tests/integration/test_local_input.py::test_warning_only_report_is_success` | RSP-TST-009, RSP-TST-015 | Historical report; 028 covers warning outcome |
| `tests/unit/test_parsing.py::test_markdown_and_yaml_normalize_identically` | RSP-TST-003 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[\xff-False-INPUT_ENCODING_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[\xef\xbb\xbfyes-False-INPUT_ENCODING_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[x: y\nx: z-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[true: str-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[x:-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[x: !!str value-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[x: !custom value-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[---\nx\n---\ny-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[x: &a foo-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[x: *a-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors['<<': foo-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[.Inf-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[1e500-False-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[front matter-True-MARKDOWN_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[---\nartifacts: []-True-MARKDOWN_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[---\nartifacts: [{}, {}]\n----True-MARKDOWN_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[---\nartifacts: [{body: hello}]\n----True-MARKDOWN_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_strict_input_errors[---\nartifacts: [\n----True-YAML_INVALID]` | RSP-TST-012 | Preserve |
| `tests/unit/test_parsing.py::test_scalars_and_exact_depth` | RSP-TST-012, RSP-TST-015 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[001-None]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[999-None]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[1000-None]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[01-ARTIFACT_ID_INVALID]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[000-ARTIFACT_ID_INVALID]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[0001-ARTIFACT_ID_INVALID]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[001\n-ARTIFACT_ID_INVALID]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_canonical_identity[001 -ARTIFACT_ID_INVALID]` | RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_structural_precedence_and_version` | RSP-TST-004, RSP-TST-014 | Preserve |
| `tests/unit/test_parsing.py::test_execution_formats` | RSP-TST-004, RSP-TST-013 | Preserve |
| `tests/unit/test_parsing.py::test_relationship_errors_and_precedence` | RSP-TST-006, RSP-TST-013 | Preserve structural cases; 024 covers decomposition |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[NUL]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[NUL.yaml]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[COM\xb9.txt]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[CONOUT$]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[report:stream]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[path.]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[path ]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[sub\\path]` | RSP-TST-011 | Preserve |
| `tests/unit/test_parsing.py::test_windows_native_path_spelling_is_inert[sub/path]` | RSP-TST-011 | Preserve |
