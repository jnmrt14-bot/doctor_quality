# Artifact formats

All artifacts are YAML files, one item per file, named by ID
(`US-001.yaml`, `TC-014.yaml`). Requirements may also be one file with a list,
since teams often have them in bulk. JSON Schemas for each live in
[`schemas/`](../../schemas/).

## Common fields

Every generated item has:

| Field | Type | Notes |
|-------|------|-------|
| `id` | string | Unique within its kind |
| `title` | string | Short, human-readable |
| `status` | `draft` \| `approved` \| `rejected` \| `obsolete` | Only `approved` items feed the next stage |
| `traces_to` | list of IDs | Upstream items this one covers |
| `review` | object, optional | `by`, `at` (ISO date-time), `notes` |
| `generated` | object, optional | `by` (tool version), `at`, `model`. Removed or kept on hand edits, the tool does not care |

## Requirement

The input. Teams write these, or import them later from Jira or Confluence.

```yaml
id: REQ-003
title: Temperature hold
kind: functional          # functional | non-functional | constraint | user-need
priority: high            # high | medium | low
text: >
  The controller shall keep the measured temperature within ±0.5 °C of the
  setpoint once stable.
rationale: Comfort and energy targets.   # optional
source: Thermostat PRD v2, section 4.1   # optional
```

Markdown is also accepted: each `## REQ-003: Temperature hold` heading starts a
requirement, and the text below it is the `text`. Missing fields default
(`kind: functional`, `priority: medium`).

## User story

```yaml
id: US-004
title: Hold the set temperature
status: draft
traces_to: [REQ-003]
as_a: homeowner
i_want: the room to stay at the temperature I set
so_that: I am comfortable without adjusting it
acceptance_criteria:
  - id: AC-1
    given: the setpoint is 21.0 °C and the room has been stable for 10 minutes
    when: the temperature is sampled every second for 5 minutes
    then: every sample is between 20.5 °C and 21.5 °C
notes: Stability definition comes from REQ-003.   # optional
```

Acceptance criteria use Given/When/Then so they translate directly into test
steps.

## Manual test case

The neutral format every adapter reads. It describes *what* to test, never
*how* a particular framework does it.

```yaml
id: TC-007
title: Temperature stays within tolerance at steady state
status: draft
traces_to: [US-004, US-004/AC-1]
type: functional          # functional | negative | boundary | performance | security | usability | regression
priority: high
level: system             # unit | integration | system | acceptance
automatable: true         # false for tests that need human judgement
tags: [hil, thermal]
preconditions:
  - Device is powered and connected over serial
  - Ambient chamber is at 18 °C
test_data:
  setpoint_c: 21.0
  tolerance_c: 0.5
steps:
  - action: Set the setpoint to {setpoint_c} °C
    expected: Device acknowledges the new setpoint
  - action: Wait until the device reports a stable state, up to 10 minutes
    expected: Device reports "stable" within 10 minutes
  - action: Read the temperature once per second for 5 minutes
    expected: Every reading is within {setpoint_c} ± {tolerance_c} °C
postconditions:
  - Setpoint is restored to the default
```

Notes:

- `{name}` placeholders in steps refer to `test_data`. Adapters turn these into
  parameters or fixtures.
- `traces_to` may point at a whole story or one acceptance criterion
  (`US-004/AC-1`), so coverage can be reported per criterion.
- `automatable: false` tests stay manual; `doctorq automate` skips them and
  `doctorq trace` lists them as manual-only rather than as gaps.

## Automation script

Scripts are code, not YAML, so they have no schema of their own. Each adapter
must:

- Name the file or test so it contains the test case ID (for example
  `test_tc_007_temperature_stays_within_tolerance`).
- Put a header comment in each script listing the test case IDs it covers and
  the tool version that generated it.
- Write a manifest, `qa/automation/<adapter>/manifest.yaml`, mapping test case
  IDs to files and test names. `doctorq trace` reads this.

## Lifecycle

```
draft ──approve──► approved ──(upstream changes)──► draft again, flagged
  │                    │
  └─reject──► rejected └─retire──► obsolete
```

When an upstream item changes after a downstream item was approved,
`doctorq validate` warns that the downstream item may be stale. It does not
change status on its own.
