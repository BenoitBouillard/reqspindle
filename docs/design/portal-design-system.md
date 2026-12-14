# Engineering Portal visual language

The portal uses semantic colors consistently across views. These are design decisions for presentation; they do not change engineering requirements or the meaning of source data.

| Meaning | Reference | Examples |
| --- | --- | --- |
| Work in progress, attention | Yellow `#EAB308` | Draft, warning |
| Review, information | Blue `#2563EB` | In review, informational diagnostic |
| Approval, success | Green `#16A34A` | Approved |
| Obsolescence, inactivity | Gray `#9CA3AF` | Obsolete, waived diagnostic |
| Error, failure | Red `#DC2626` | Error diagnostic |

Shared CSS semantic tokens provide light and dark variants for marks and, where needed, higher-contrast text. Lifecycle badges, chart segments and legends share the same tokens. Status and severity remain explicit in text; color is never the only indication. Avoid implying success or failure where the underlying data is unknown or unavailable.

Artifact type colors in graph visualizations are categorical: they identify types, not lifecycle or diagnostic meaning. Their legend and labels explain the categories. Navigation and focus accents are interface affordances, not status indicators. New views should reuse semantic tokens for status, preserve readable contrast in both themes, and retain labels and other non-color cues.
