---
schema_version: "0.1"
artifacts:
  - id: DEMO-REQ-001
    type: requirement
    title: Respond to a health request
    status: draft
    description: The service shall return HTTP 200 to a valid health request while operational.
    relationships:
      - type: addresses
        target: DEMO-UC-001
---
## Operational context

An operator uses the health response to decide whether to route requests to this service instance.
