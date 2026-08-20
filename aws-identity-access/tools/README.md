# tools/

Identity **domain automation** (I-10, OD-19): tooling that operates within this repository's
governed desired state. Runtime elevation execution lives in `aws-privileged-access`.

## Validator

```
python tools/validate.py              # validate the deployable tree
python tools/validate.py --file F     # validate one file (used for invalid examples)
python tools/test_validate.py         # executable proof: examples and schemas agree
```

`validate.py` needs Python 3.10+ with PyYAML; nothing else. It performs, in order:

1. **Schema** — every routed `.yml` against `schemas/` (routing table in `schemas/README.md`).
2. **Path↔name** — filename = `name`; assignment directory = `ou`; `<account>.yml` = `account`;
   `_`-prefixed filenames for `accounts`/`ou` scopes.
3. **Inventory resolution** — every account/OU/Region reference against
   `inventory/organization-inventory.fixture.yml`. Absent names **fail** (`E-INV-UNKNOWN`);
   `status: requested` names **pass with a deferred warning** (`W-INV-DEFERRED`) and are never
   reported as invalid (RD-08).
4. **Reference integrity** — trust profiles, boundaries, inline policies, group principals,
   permission sets, IAM-group members, role-to-role trust targets.
5. **Reserved namespaces** — no configuration in runtime-owned namespaces (`pa-*`).
6. **Exclusions** — no representation of AWS-owned/generated principals
   (`excluded_role_patterns`).
7. **Exception hygiene** — every `review_date` (IAM users/groups, USER-principal assignments,
   boundary exceptions) must be unexpired; expired dates fail CI.
8. **ID scan** — no raw 12-digit account IDs outside the inventory fixture
   (`external_account_id` in trust profiles is third-party data and exempt).
9. **Trust hygiene** — cross-account sources well-formed (`external_id` mandatory with external
   accounts), no wildcard-leading OIDC subjects.

Error/warning codes are documented in `validate.py`'s docstring and asserted by
`test_validate.py` against `examples/invalid/`.

Known limitation (deliberate): expiry checking fails the *build*, which alerts the wrong person
at the wrong time — recertification needs a scheduled report to owners before expiry.
Implementation deferred with OD-11 (cadence/ownership).
