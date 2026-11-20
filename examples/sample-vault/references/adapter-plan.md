# Domain adapter

The implemented adapter reads a structured Flow web shot manifest, checks current supported mode/duration combinations, references, dependencies, declared continuity state, runtime, output count, and a dated credit estimate. It renders a copy-ready Markdown packet and JSON findings.

The separate review helper summarizes operator-supplied candidate ratings and refuses to manufacture an overall score when viewing or listening evidence is missing.

Neither adapter submits requests, reads account credentials, verifies actual attachment contents, or judges media. Native Flow tools, API execution, automatic media analysis, upscaling quotes, and paid retries are outside this adapter's contract.

Acceptance is recorded by tests/test_flow_studio.py and the pipeline smoke test. The structured adapter manifest names the real implementation and fixtures.
