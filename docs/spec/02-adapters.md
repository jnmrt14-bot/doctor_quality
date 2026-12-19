# Adapter interface

An adapter turns approved manual test cases into runnable scripts for one
framework. The core knows nothing about browsers, serial ports or test
runners; adapters do.

## What an adapter provides

Adapters are Python packages registered through the
`doctor_quality.adapters` entry point, so third parties can publish their own.

```python
class Adapter(Protocol):
    name: str                  # "pytest", "playwright-ts", "robot", ...
    product_types: list[str]   # which product types it suits: web, api, mobile, embedded, desktop
    language: str              # "python", "typescript", "c", ...

    def config_schema(self) -> dict:
        """JSON Schema for this adapter's section of doctorq.yaml."""

    def plan(self, testcases: list[TestCase], config: AdapterConfig) -> list[PlannedFile]:
        """Decide which files to write and which test cases go in each.
        Deterministic: no LLM calls."""

    def build_prompt(self, file: PlannedFile, context: GenerationContext) -> Prompt:
        """Build the LLM prompt for one file: the test cases, the adapter's
        coding conventions, the team's existing code samples, and any
        support code (fixtures, page objects, device drivers) it may use."""

    def postprocess(self, file: PlannedFile, code: str) -> str:
        """Format and check the generated code (for example run black or
        prettier, check it parses). Raise on failure so the core can retry."""

    def scaffold(self, config: AdapterConfig) -> list[PlannedFile]:
        """One-off support files: conftest.py, playwright.config.ts,
        device fixtures, requirements or package.json entries."""

    def run_command(self, config: AdapterConfig) -> list[str] | None:
        """The command that runs the generated tests, used by
        `doctorq automate --verify`. None if the tests cannot run here
        (for example they need a hardware bench)."""
```

## Support code: the key to embedded and complex products

Generated tests are only reliable if they call well-defined helpers rather than
inventing them. Each adapter config may point at **support modules** the team
owns, such as a page object library, an API client, or a device driver that
wraps serial or CAN commands. The adapter includes their public signatures in
the prompt and the LLM is told to use only those helpers.

If no support code exists, `scaffold` writes a stub module with the helpers the
test cases need (for example `device.set_setpoint(c)`), clearly marked
`TODO: implement`, so the team fills in the real hardware calls once.

## First adapters (step 3)

| Adapter | Product types | Language | Notes |
|---------|---------------|----------|-------|
| `pytest` | api, embedded, desktop | Python | Uses fixtures for setup and teardown; `test_data` becomes `pytest.mark.parametrize` where there are several values. Hardware-in-the-loop through a team-supplied or scaffolded device fixture (pyserial, python-can) |
| `playwright-ts` | web | TypeScript | Page objects for any page touched by more than one test; uses role and label locators over CSS |

## Likely next adapters (step 4)

`playwright-py`, `cypress`, `selenium-java`, `rest-assured`, `appium`,
`robot` (keyword-driven, good for mixed teams), `unity-ceedling` (C firmware
unit tests), `googletest` (C++).
