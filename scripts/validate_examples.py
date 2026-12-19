"""Check every sample artifact against the JSON Schemas and check trace links.

Temporary helper for step 1. Step 2 replaces it with `doctorq validate`.
Usage: python scripts/validate_examples.py
"""
import json
import pathlib
import sys

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"


def load_registry():
    registry = Registry()
    for path in SCHEMAS.glob("*.schema.json"):
        schema = json.loads(path.read_text())
        resource = Resource.from_contents(schema)
        registry = registry.with_resource(schema["$id"], resource)
    return registry


def validator(name, registry):
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text())
    return Draft202012Validator(schema, registry=registry)


def main():
    registry = load_registry()
    req_v = validator("requirements-file", registry)
    story_v = validator("story", registry)
    tc_v = validator("testcase", registry)
    errors = []

    for project in sorted((ROOT / "examples").iterdir()):
        qa = project / "qa"
        known = set()
        for f in (qa / "requirements").glob("*.yaml"):
            data = yaml.safe_load(f.read_text())
            errors += [f"{f}: {e.message}" for e in req_v.iter_errors(data)]
            known |= {r["id"] for r in data.get("requirements", [])}
        for f in (qa / "requirements").glob("*.md"):
            for line in f.read_text().splitlines():
                if line.startswith("## ") and ":" in line:
                    known.add(line[3:].split(":", 1)[0].strip())

        items = []
        for kind, v in (("stories", story_v), ("testcases", tc_v)):
            for f in sorted((qa / kind).glob("*.yaml")):
                data = yaml.safe_load(f.read_text())
                errors += [f"{f}: {e.message}" for e in v.iter_errors(data)]
                items.append((f, data))
                known.add(data["id"])
                for ac in data.get("acceptance_criteria", []):
                    known.add(f"{data['id']}/{ac['id']}")

        for f, data in items:
            for ref in data.get("traces_to", []):
                if ref not in known:
                    errors.append(f"{f}: traces_to {ref} does not exist")
        print(f"{project.name}: {len(items)} items, {len(known)} ids")

    for e in errors:
        print("ERROR", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
