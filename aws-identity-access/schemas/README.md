# Configuration schemas

JSON Schema (draft 2020-12 subset, authored in YAML) for every governed configuration type.
`tools/validate.py` routes each file to its schema by path:

| Path | Schema | Kind |
|---|---|---|
| `configuration/defaults.yml` | `defaults.schema.yml` | defaults |
| `configuration/identity-center/configuration/instance.yml` | `instance.schema.yml` | instance |
| `configuration/identity-center/identity-source/verification.yml` | `verification.schema.yml` | verification |
| `configuration/identity-center/identity-source/*.yml` | `identity-source.schema.yml` | identity-source |
| `configuration/identity-center/groups/*.yml` | `group.schema.yml` | group |
| `configuration/identity-center/permission-sets/*.yml` | `permission-set.schema.yml` | permission-set |
| `configuration/identity-center/assignments/<ou>/*.yml` | `assignment.schema.yml` | assignment |
| `configuration/trust-profiles/*.yml` | `trust-profile.schema.yml` | trust-profile |
| `configuration/boundaries/*.yml` | `policy.schema.yml` | policy (boundaries are managed policies) |
| `configuration/accounts/<account>/roles/*.yml` | `role.schema.yml` | role |
| `configuration/accounts/<account>/policies/*.yml` | `policy.schema.yml` | policy |
| `configuration/accounts/<account>/users/*.yml` | `iam-user.schema.yml` | iam-user |
| `configuration/accounts/<account>/groups/*.yml` | `iam-group.schema.yml` | iam-group |

`governance/runtime-mutations/*.yml` is **not** validated here: runtime-mutation contracts
validate against the canonical schema owned by `aws-organization-governance`
(`governance/schemas/`). The validator parse-checks them only.

Schemas express structural policy (RD-05's USER-exception rule lives in
`assignment.schema.yml`, not in a linter). Reference *resolution* — trust profiles, boundaries,
policies, groups, permission sets, inventory names — is the validator's job
(`tools/README.md`). Schema changes are enforcement changes: this directory carries the
repository's strictest CODEOWNERS set.
