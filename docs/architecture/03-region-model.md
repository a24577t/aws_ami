---
status: normative
destination: all
decided: 2026-08-17
---

# Region Model

Region is **not** a generic inheritance layer. There is no organization → account → region
override hierarchy created for symmetry. Region appears only where a repository's subject matter
is genuinely regional.

## Authoritative regional inventory

`aws-organization-governance` owns the single authoritative Region list:

```hcl
enabled_regions = [
  "us-east-1",
  "us-east-2",
  "us-west-2"
]
```

Regional account-security baselines consume this inventory and iterate over the approved Regions
**uniformly** — one list, no per-region variance. A genuine per-region exception is the trigger to
add structure, not before.

## Per-repository posture

### aws-identity-access — no account/Region hierarchy

IAM Identity Center Regions are a **platform property**, not an account/Region inheritance
dimension. The organization instance supports a primary Region and replication to additional
Regions (subject to AWS prerequisites); replicated data can include workforce identities,
permission sets, assignments, sessions, and related metadata.

Represent this as platform configuration:

```text
identity-center/
└── configuration/
    └── instance.tfvars
```

```hcl
primary_region = "us-east-1"

additional_regions = [
  "us-west-2"
]
```

The following structure MUST NOT be created:

```text
identity-access/
└── accounts/
    └── regions/        # prohibited
```

### aws-privileged-access — no Region hierarchy

A particular privileged request MAY specify a Region when the target AWS operation is regional.
That is request data, not configuration structure.

### aws-ami-security — the deliberate exception

AMIs are regional artifacts, so account → Region remains part of the distribution model:

```text
aws-ami-security/
└── distribution/
    └── accounts/
        ├── security-tooling/
        │   ├── account.tfvars
        │   └── regions/
        │       ├── us-east-1.tfvars
        │       └── us-west-2.tfvars
        │
        └── production-payments/
            ├── account.tfvars
            └── regions/
                ├── us-east-1.tfvars
                └── us-west-2.tfvars
```

The AMI repository does **not** maintain an independent authoritative Region list. It consumes the
organization-governance inventory and may select a permitted subset as distribution targets:

```text
aws-organization-governance
        │
        └── authoritative enabled_regions
                      │
                      ▼
               aws-ami-security
                      │
              selects valid targets
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
       account                  account
          │                       │
       regions                 regions
```

Validation MUST reject any AMI-repo region file not present in `enabled_regions`
([02-configuration-model.md](./02-configuration-model.md#validation-requirements)).
