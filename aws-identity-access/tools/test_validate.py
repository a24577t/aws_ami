#!/usr/bin/env python3
"""Executable proof that the examples and schemas agree.

1. The deployable tree validates with ZERO errors and at least one
   W-INV-DEFERRED warning (the requested-account assignment, RD-08).
2. Every invalid example fails with its documented code.
3. Every schema file parses and declares an object type.
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import REPO, Validator  # noqa: E402

EXPECTED_INVALID = {
    "examples/invalid/configuration/identity-center/assignments/production/payments-prod.yml": "E-INV-UNKNOWN",
    "examples/invalid/configuration/identity-center/assignments/security/security-tooling.yml": "E-SCHEMA",
    "examples/invalid/configuration/identity-center/permission-sets/pa-emergency-admin.yml": "E-NS-RESERVED",
    "examples/invalid/configuration/accounts/security-tooling/policies/evidence-restricted.yml": "E-ID-LITERAL",
    "examples/invalid/configuration/accounts/shared-services/roles/rogue-admin.yml": "E-TRUST-WILDCARD",
    "examples/invalid/configuration/accounts/legacy-billing/users/svc-old-integration.yml": "E-EXP-EXPIRED",
    "examples/invalid/configuration/identity-center/groups/data-team.yml": "E-NAME",
    "examples/invalid/configuration/accounts/shared-services/policies/do-anything.yml": "E-POLICY-WIDE",
}

failures = []


def check(label, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(label)


# 1. deployable tree: zero errors, deferred warning present
v = Validator(REPO)
v.run_tree()
check("deployable tree has zero errors", not v.errors, "; ".join(v.errors[:5]))
deferred = [w for w in v.warnings if "W-INV-DEFERRED" in w]
check("requested-account reference reported as deferred", bool(deferred))
check("deferred wording never says 'invalid'",
      all("invalid" not in w.lower() for w in deferred))

# 2. invalid examples fail for their documented reason
for rel, code in EXPECTED_INVALID.items():
    vi = Validator(REPO)
    vi.run_single(REPO / rel)
    codes = " ".join(vi.errors)
    check(f"{rel} -> {code}", code in codes,
          f"got: {vi.errors or vi.warnings or ['no findings']}")

# 3. schemas parse and are object schemas
for p in sorted((REPO / "schemas").glob("*.schema.yml")):
    s = yaml.safe_load(p.read_text(encoding="utf-8"))
    check(f"schema {p.name} parses as object schema",
          isinstance(s, dict) and s.get("type") == "object")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
