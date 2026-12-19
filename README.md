# doctor_quality

A command-line QA assistant for engineers. Give it system requirements and user
needs, and it produces, with a human review at every stage:

1. **User stories** with acceptance criteria
2. **Manual test cases**, written in a neutral, framework-independent format
3. **Automation scripts** for whichever framework the team uses (pytest,
   Playwright, Robot Framework, Unity, and more through adapters)

Every generated item links back to the requirement it came from, so coverage
and traceability come for free.

It works for any kind of product: web apps, APIs, mobile apps and embedded
hardware. Teams starting from nothing need only a requirements file. Teams with
existing test plans, templates, automation repos or Jira and Confluence content
can feed those in as optional context.

> **Status:** Step 1 of 4 (specification). No code yet. See the plan below.

## Plan

| Step | What | Status |
|------|------|--------|
| 1 | Define the spec: artifact formats, adapter interface, project config, samples | **In review** |
| 2 | Core CLI: requirements → stories → manual test cases, with review gates and traceability | Not started |
| 3 | First adapters: pytest and Playwright, verified against the samples | Not started |
| 4 | Expand: more adapters, Jira and Confluence import, defect triage, web app | Not started |

## Specification

- [Overview: pipeline, CLI commands, repo layout](docs/spec/00-overview.md)
- [Artifact formats: requirements, stories, test cases](docs/spec/01-artifact-formats.md)
- [Adapter interface](docs/spec/02-adapters.md)
- [Project config (`doctorq.yaml`)](docs/spec/03-project-config.md)
- JSON Schemas for every artifact: [`schemas/`](schemas/)

## Samples

- [`examples/web-todo`](examples/web-todo): a small web to-do app (Playwright target)
- [`examples/embedded-thermostat`](examples/embedded-thermostat): a thermostat
  controller tested over a serial port (pytest hardware-in-the-loop target)

Each sample has a requirements file, a config file, and hand-written examples of
the stories and test cases the tool should generate.
