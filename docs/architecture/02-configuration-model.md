---
status: normative
destination: all
decided: 2026-08-17
---

# Configuration Model

## Path rule

> Human/business entities use human-readable names in paths. Stable AWS vocabulary identifiers
> that are themselves the human-recognized name MAY be used directly. Generated identifiers remain
> inside configuration.

Directory names are for people. Valid:

```text
accounts/production-payments/
ous/security/
regions/us-east-1.tfvars
```

Region codes are permitted path segments because they are stable, globally unique, and *are* the
name humans use. Generated identifiers (`o-…`, `ou-…`, account IDs, AMI IDs) MUST NOT appear in
paths.

## Reference layout

```text
aws-organization-governance/
└── organizations/
    └── enterprise/
        ├── organization.tfvars
        ├── ous/
        │   ├── security/
        │   │   └── ou.tfvars
        │   ├── production/
        │   │   └── ou.tfvars
        │   └── nonproduction/
        │       └── ou.tfvars
        │
        └── accounts/
            ├── security-tooling/
            │   └── account.tfvars
            ├── log-archive/
            │   └── account.tfvars
            └── production-payments/
                └── account.tfvars
```

The authoritative AWS identifiers live inside those files:

```hcl
# organizations/enterprise/organization.tfvars

organization_name = "enterprise"
organization_id   = "o-a1b2c3d4"
```

```hcl
# ous/security/ou.tfvars

ou_name = "security"
ou_id   = "ou-abcd-12345678"
```

```hcl
# accounts/security-tooling/account.tfvars

account_name = "security-tooling"
account_id   = "123456789012"

environment  = "security"
owner        = "cloud-security"
ou           = "security"
```

The path is a human locator. Automation MUST use the authoritative key from configuration and
MUST NOT derive AWS identity from the directory name.

## Validation requirements

1. The human-readable path and configuration metadata MUST agree (e.g., directory
   `accounts/security-tooling/` ↔ `account_name = "security-tooling"`).
2. Every region file in a distribution tree MUST be a member of the authoritative
   `enabled_regions` inventory owned by `aws-organization-governance`
   ([03-region-model.md](./03-region-model.md)).

## Generated-identifier invariant

> A workflow-generated identifier becomes governed configuration only when it becomes a durable
> addressing identity for a long-lived governed entity. Per-build/per-release artifact identifiers
> remain outputs.

```text
AWS account ID
    → durable identity
    → governed configuration

OU ID
    → durable identity
    → governed configuration

AMI ID
    → version/build artifact
    → generated output/reference
```

All other generated identifiers MUST be classified using this rule rather than handled
case-by-case. The write-back mechanics for vended account IDs are defined in
[06-account-lifecycle.md](./06-account-lifecycle.md).
