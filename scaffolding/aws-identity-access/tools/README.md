# tools/

Identity automation and validation tooling. Automation resides with the authority it exercises
(I-10) — durable-plane identity automation lives here; runtime elevation execution lives in
`aws-privileged-access`.

Required validation checks (run in CI, see `.github/workflows/`):

1. **Schema** — every `.yml` under `configuration/` validates against its schema
   ([../schemas/README.md](../schemas/README.md)).
2. **Path↔name** — filename = `name`; account directory = inventory account name; assignment
   file/dir = `account`/`ou` fields.
3. **Inventory resolution** — every account/OU reference exists in the organization inventory
   (consumption model: OD-21). Names absent from the inventory FAIL; references to
   `status: requested` entries PASS (optionally warn) as deployment-deferred (RD-08) — report
   "deferred", never "invalid".
4. **Reference integrity** — `trust_profile`, `permission_boundary`, inline policy, group
   member, and `permission_set` references resolve to files in this repository.
5. **Reserved namespaces** — no configuration defines resources matching
   `reserved_namespaces` (defaults.yml).
6. **Exclusions** — drift/reconciliation tooling ignores `excluded_role_patterns`.
7. **Exception hygiene** — every user/group (and USER-principal assignment) carries
   `justification` and an unexpired `review_date`; expired dates fail CI.
