---
status: normative
destination: all
decided: 2026-08-17
---

# Configuration Model

## Format

Configuration files are **YAML with the `.yml` extension**, platform-wide — including
runtime-mutation contracts (`governance/runtime-mutations/<contract>.yml`,
[RD-04](./11-decision-register.md#rd-04)). Terraform consumes configuration via decode; JSON
Schemas in each repository's `schemas/` directory validate every file in CI. One resource per
file.

## Path rule

> Human/business entities use human-readable names in paths. Stable AWS vocabulary identifiers
> that are themselves the human-recognized name MAY be used directly. Generated identifiers remain
> inside configuration.

Directory names are for people. Valid:

```text
accounts/production-payments/
ous/security/
regions/us-east-1.yml
```

Region codes are permitted path segments because they are stable, globally unique, and *are* the
name humans use. Generated identifiers (`o-…`, `ou-…`, account IDs, AMI IDs) MUST NOT appear in
paths or filenames.

## Reference layout

```text
aws-organization-governance/
└── organizations/
    └── enterprise/
        ├── organization.yml
        ├── ous/
        │   ├── security/
        │   │   └── ou.yml
        │   ├── production/
        │   │   └── ou.yml
        │   └── nonproduction/
        │       └── ou.yml
        │
        └── accounts/
            ├── security-tooling/
            │   └── account.yml
            ├── log-archive/
            │   └── account.yml
            └── production-payments/
                └── account.yml
```

The authoritative AWS identifiers live inside those files:

```yaml
# organizations/enterprise/organization.yml

organization_name: enterprise
organization_id: o-a1b2c3d4
```

```yaml
# ous/security/ou.yml

ou_name: security
ou_id: ou-abcd-12345678
```

```yaml
# accounts/security-tooling/account.yml

account_name: security-tooling
account_id: "123456789012"

environment: security
owner: cloud-security
ou: security
```

The path is a human locator. Automation MUST use the authoritative key from configuration and
MUST NOT derive AWS identity from the directory name.

## Single binding, downstream by name

The name→ID binding for each generated identifier lives in **exactly one place** — for accounts,
the org repository's `account.yml` (written back by the vending flow,
[RD-01](./11-decision-register.md#rd-01)). Downstream repositories reference governed entities
**by name only** and resolve IDs through the organization inventory at execution time
([RD-06](./11-decision-register.md#rd-06)); they MUST NOT carry duplicate copies of the binding.
Validation fails on any reference to a name **absent** from the inventory; a reference to an
account with `status: requested` is **valid but deployment-deferred**
([RD-08](./11-decision-register.md#rd-08)). Account names are immutable once active — a rename is
a governed cross-repository change ([OD-12](./11-decision-register.md#od-12)).

## Validation requirements

1. The human-readable path and configuration metadata MUST agree (e.g., directory
   `accounts/security-tooling/` ↔ `account_name: security-tooling`; file `<role-name>.yml` ↔
   `name: <role-name>`).
2. Every region file in a distribution tree MUST be a member of the authoritative
   `enabled_regions` inventory owned by `aws-organization-governance`
   ([03-region-model.md](./03-region-model.md)).
3. Every downstream reference to an account, OU, or Region MUST resolve against the organization
   inventory. References to `status: requested` entries pass (optionally with a warning) as
   deferred ([RD-08](./11-decision-register.md#rd-08)).

## Generated-identifier invariant

> A workflow-generated identifier becomes governed configuration only when it becomes a durable
> addressing identity for a long-lived governed entity. Per-build/per-release artifact identifiers
> remain outputs.

```text
AWS account ID
    → durable identity
    → governed configuration (in the org repository only)

OU ID
    → durable identity
    → governed configuration (in the org repository only)

AMI ID
    → version/build artifact
    → generated output/reference
```

All other generated identifiers MUST be classified using this rule rather than handled
case-by-case. The write-back mechanics for vended account IDs are defined in
[06-account-lifecycle.md](./06-account-lifecycle.md).
