# Project config: `doctorq.yaml`

One file at the root of the team's repo. `doctorq init` writes it.

```yaml
version: 1

project:
  name: Thermostat controller
  product_type: embedded        # web | api | mobile | embedded | desktop | mixed
  description: >
    Wall-mounted thermostat. Talks to the bench over USB serial at 115200 baud.

paths:                          # all optional, these are the defaults
  requirements: qa/requirements
  context: qa/context
  stories: qa/stories
  testcases: qa/testcases
  automation: qa/automation

ids:
  requirement_pattern: "REQ-\\d+"   # or "PROJ-\\d+" to match Jira keys
  story_prefix: US
  testcase_prefix: TC

generation:
  provider: anthropic             # LLM provider
  model: claude-sonnet-5-5
  # API key comes from the ANTHROPIC_API_KEY environment variable, never this file
  stories_per_requirement: auto   # or a number
  testcase_types: [functional, negative, boundary]   # which kinds to generate
  style_notes: >                  # free text added to every prompt
    Use metric units. Steps should be one action each.

context:                          # optional files to learn conventions from
  - qa/context/test-plan-template.md
  - qa/context/existing-tests/**/*.py

review:
  require_approval: true          # false lets each stage read drafts
  approvers: []                   # optional list of allowed names or emails

adapters:
  - name: pytest
    output: qa/automation/pytest
    support_modules:
      - tests/support/device.py   # existing helpers the generated tests must use
    options:
      fixtures_file: conftest.py
      markers: [hil]
```

A project may list several adapters, for example `pytest` for the API and
`playwright-ts` for the UI. `doctorq automate` runs all of them unless
`--adapter` picks one. Which test cases go to which adapter is decided by
optional `select` rules on each adapter entry:

```yaml
adapters:
  - name: playwright-ts
    select: { tags: [ui] }
  - name: pytest
    select: { tags: [api, hil] }
```
