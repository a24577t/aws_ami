# Configuration schemas

JSON Schema (draft 2020-12, authored in YAML) for every configuration type in this repository.
CI validates each `.yml` under `configuration/` against the schema for its directory:

| Path | Schema |
|---|---|
| `configuration/defaults.yml` | `defaults.schema.yml` |
| `configuration/trust-profiles/*.yml` | `trust-profile.schema.yml` |
| `configuration/boundaries/*.yml` | `policy.schema.yml` (boundaries are managed policies) |
| `configuration/accounts/*/roles/*.yml` | `role.schema.yml` |
| `configuration/accounts/*/policies/*.yml` | `policy.schema.yml` |
| `configuration/accounts/*/users/*.yml` | `user.schema.yml` |
| `configuration/accounts/*/groups/*.yml` | `group.schema.yml` |
| `configuration/identity-center/permission-sets/*.yml` | `permission-set.schema.yml` |
| `configuration/identity-center/assignments/*/*.yml` | `assignments.schema.yml` |

Runtime-mutation contracts (`governance/runtime-mutations/*.yml`) validate against the
**canonical schema owned by `aws-organization-governance`** (`governance/schemas/`), not against
schemas in this directory.

Schema changes are enforcement changes — this directory carries the repository's strictest
CODEOWNERS set.
