# Product vision and scope

ReqSpindle keeps requirements, architecture, verification and their traceability in Git, alongside the source and tests they describe. Humans can review changes with ordinary diffs, and AI coding agents can consume structured artifacts and reports. The same source can feed an interactive static engineering portal and other tools.

## Reference scenarios

- **Single repository.** ReqSpindle maintains its own engineering artifacts and eventually publishes a portal through the same configuration and tooling available to any project. The team authors and reviews the bootstrap artifacts manually.
- **Multiple repositories.** ApiScale brings together a system repository for actors, use cases, system requirements, architecture, interfaces and system verification, a server repository for software requirements, implementation and tests, and a firmware repository for embedded requirements, implementation, hardware tests and production bench software. Independently identified revisions form a collection. The portal resolves typed links across all three repositories. ApiScale supplies a reference scenario for general configuration and behavior.

## Product boundary

The product covers file-based artifact management, schema and semantic validation, traceability, evidence assessment and static publication. It targets Linux and macOS for local use and CI, and standard static hosts for publication. The [approved M4 platform amendment](../reviews/m4-windows-platform-scope-approval.md) withdrew official Windows runtime support. Git is the source of truth. Related artifacts, source and tests should be versioned together where they share a development unit. The core accepts provider-neutral Git checkouts.

Authoring and review begin through Git workflows. A hosted authoring service, centralized database, user management, domain-specific integrations and a JavaScript build framework are outside the initial roadmap. The bootstrap provides reviewable definitions, schemas and examples. M1 originally targeted Windows, macOS and Linux with Python 3.11 as the proposed minimum for the installable validation package. That historical platform scope applies to the releases and evidence that established it. ReqSpindle remains an independent tool and keeps its engineering artifacts beside its implementation and tests. Source code, artifacts and documentation are in English.
