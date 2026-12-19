# Overview

## Goals

- Turn requirements into user stories, manual test cases and automation scripts.
- Work for any product type, from web apps to embedded hardware.
- Keep a human in charge: nothing moves to the next stage until someone approves it.
- Keep everything as plain files in a git repo, reviewable in pull requests.
- Trace every story, test case and script back to a requirement.

## Non-goals for the first version

- A web interface (step 4).
- Defect triage (step 4).
- Running tests against hardware the tool does not have access to. The tool
  generates scripts; the team's own CI or bench runs them.

## The pipeline

```
requirements ──► user stories ──► manual test cases ──► automation scripts
     │                │                  │                     │
  (input)          review             review               review + run
```

Each arrow is one CLI command. Each stage writes files with
`status: draft`. An engineer edits them if needed and marks them `approved`
(by hand or with `doctorq approve`). The next stage only reads approved items,
unless the engineer passes `--include-drafts`.

Optional **context** (existing test plans, templates, style guides, sample test
code) is read at every stage so the output matches the team's conventions.

## CLI commands (planned)

| Command | What it does |
|---------|--------------|
| `doctorq init` | Creates `doctorq.yaml` and the `qa/` folder, asking about product type and frameworks |
| `doctorq stories` | Reads requirements, writes user stories to `qa/stories/` |
| `doctorq testcases` | Reads approved stories, writes manual test cases to `qa/testcases/` |
| `doctorq automate [--adapter NAME]` | Reads approved test cases, writes scripts through an adapter |
| `doctorq approve ID...` | Marks items approved, recording who and when |
| `doctorq trace` | Prints a coverage matrix: requirement → stories → test cases → scripts, and flags gaps |
| `doctorq validate` | Checks every file against the schemas and checks that every link resolves |
| `doctorq adapters` | Lists installed adapters |

Every generating command takes `--only ID` to regenerate a single item, and
never overwrites an approved item unless given `--force`.

## Repo layout (in the team's product repo)

```
doctorq.yaml                 project config
qa/
  requirements/              input: requirements files (YAML or Markdown)
  context/                   optional: existing plans, templates, style guides
  stories/US-001.yaml        generated user stories
  testcases/TC-001.yaml      generated manual test cases
  automation/<adapter>/...   generated scripts, one folder per adapter
  trace.md                   generated coverage report
```

## How generation works

The CLI calls an LLM (Claude through the Anthropic API by default) with a
prompt built from: the input items, the relevant schema, the project config, and
any context files. The response must validate against the schema; if it does
not, the CLI retries once with the validation errors, then fails loudly. The LLM
provider sits behind a small interface so a team can swap it.

## IDs and traceability

- Requirements: `REQ-<n>` (or the team's own IDs, such as Jira keys)
- User stories: `US-<n>`
- Test cases: `TC-<n>`
- Scripts carry the test case ID in their name and in a comment or tag

Each item lists the IDs it traces to (`traces_to`). `doctorq trace` walks
these links and reports requirements with no stories, stories with no test
cases, and test cases with no scripts.
