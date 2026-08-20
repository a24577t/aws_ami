# Invalid examples — NON-DEPLOYABLE

Each file below violates exactly one governed rule and MUST fail validation for its documented
reason. The directory mirrors `configuration/` so the validator can infer each file's kind from
its path. `tools/test_validate.py` asserts every expected failure; the normal validation run
skips this tree entirely.

| File | Violates | Expected code |
|---|---|---|
| `configuration/identity-center/assignments/production/payments-prod.yml` | References an account name absent from the organization inventory (RD-06). Note the contrast: a `requested` account would be a WARNING (deferred, RD-08); an unknown name is an ERROR. | `E-INV-UNKNOWN` |
| `configuration/identity-center/assignments/security/security-tooling.yml` | USER principal without the mandatory exception block (RD-05) | `E-SCHEMA` |
| `configuration/identity-center/permission-sets/pa-emergency-admin.yml` | Defines a permission set in the runtime-owned reserved namespace (`pa-*`) | `E-NS-RESERVED` |
| `configuration/accounts/security-tooling/policies/evidence-restricted.yml` | A raw 12-digit account ID copied into downstream configuration (RD-06) | `E-ID-LITERAL` |
| `configuration/accounts/shared-services/roles/rogue-admin.yml` | Raw trust document in a role file instead of a trust-profile reference | `E-SCHEMA` |
| `configuration/accounts/legacy-billing/users/svc-old-integration.yml` | Expired `review_date` — recertification lapsed | `E-EXP-EXPIRED` |
| `configuration/identity-center/groups/data-team.yml` | Filename does not equal the resource `name` (path rule) | `E-NAME` |
| `configuration/accounts/shared-services/policies/do-anything.yml` | Allow `*`/`*` in an ordinary account policy — that shape is legitimate only in a permission boundary | `E-POLICY-WIDE` |
