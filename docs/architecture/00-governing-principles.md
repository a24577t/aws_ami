---
status: normative
destination: all
decided: 2026-08-17
---

# Governing Principles

These invariants bind every repository, document, and implementation decision in the platform.
A change that violates an invariant is an architecture change and MUST be made here first.

## I-1 — Identity chain

```text
Human-readable path
        │
        ▼
governed configuration
        │
        ▼
authoritative AWS key
```

Paths locate things for people. Configuration holds the authoritative AWS identifiers. Automation
MUST use the authoritative key from configuration and MUST NOT derive AWS identity from a
directory name. See [02-configuration-model.md](./02-configuration-model.md).

## I-2 — Enforcement-plane principle

> Use the highest-authority AWS-native enforcement mechanism that correctly expresses the security
> requirement; use Terraform to govern durable desired state around it; use CloudFormation only
> where distributed resource creation is required; use APIs for explicitly authorized runtime
> actions.

The per-requirement selection procedure is defined in
[04-enforcement-plane-precedence.md](./04-enforcement-plane-precedence.md).

## I-3 — Plane assignment

```text
persistent state      → Terraform
organization fan-out  → Terraform-owned StackSets
temporary action      → AWS API
```

CloudFormation is a distribution mechanism controlled by Terraform, never a second source of
governance authority.

## I-4 — Organization inventory flows downstream

```text
organization inventory
        │
        ├── accounts
        ├── OUs
        └── enabled Regions
              │
              ▼
      downstream repositories
```

`aws-organization-governance` owns the authoritative inventory of accounts, OUs, and enabled
Regions. Downstream repositories consume it and MUST NOT maintain independent authoritative copies.

## I-5 — Resource authority ≥ runtime authority

```text
resource-owning repository
        │
        └── defines allowed runtime-mutation contract
                    │
                    ▼
            aws-privileged-access
                    │
                    └── executes approved runtime operation
```

A lower-authority execution repository MUST NOT grant itself authority over higher-level state.
See [05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md).

## I-6 — Reconciliation invariant

> No desired-state reconciliation plane may overwrite an active authorized runtime mutation until
> its owning security workflow releases or reconciles that mutation.

This applies to Terraform, CloudFormation/StackSets, service-native organization policy
mechanisms, and any future reconciliation engine. Divergence may also be deliberately
unsupported: higher-authority enforcement planes may intentionally prohibit runtime divergence,
and contracts MUST support `incident_divergence.supported = false` —
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#incident-divergence-may-be-unsupported-by-design).

## I-7 — Authority ordering

```text
organization governance  >  identity/access  >  privileged access
```

Higher authority carries stricter change control, not looser. The domain repositories
(`aws-security-services`, `aws-ami-security`) operate under organization enforcement authority
via the domain-contract pattern ([I-9](#i-9--domain-content-vs-organization-enforcement)); the
rank of `aws-security-services` within this ordering is open
([OD-20](./11-decision-register.md#od-20)). The management account, which sits outside the
platform's own technical guardrails, carries the strictest human controls of all
([08-management-account.md](./08-management-account.md)).

## I-8 — Boundaries follow authority and lifecycle

Repositories are bounded by who has authority over a change and what lifecycle the change follows —
never by AWS object type. A change involving a role, a policy, and an assignment that share one
authority boundary MUST be expressible as one atomic pull request.

## I-9 — Domain content vs. organization enforcement

```text
domain repository
   │  owns security content/intent
   │  publishes immutable/pinned contract versions
   ▼
aws-organization-governance
      owns organization-level enforcement
      consumes pinned contract versions
```

Enforcement consumes immutable/pinned domain contracts, **never another repository's moving main
branch**. Propagation mechanics and revocation SLA:
[OD-22](./11-decision-register.md#od-22).

## I-10 — Automation resides with its authority

Automation lives in the repository whose authority it exercises. There is no central
platform-automation repository initially; shared libraries may be extracted later without moving
authority. Residency mapping:
[01-repository-boundaries.md](./01-repository-boundaries.md#automation-residency).

## The platform in one picture

```text
                 ORGANIZATION AUTHORITY
                         │
           ┌─────────────┴─────────────┐
           ▼                           ▼
 Declarative policies         Service-native org
  where supported                 management
           │                           │
           └─────────────┬─────────────┘
                         ▼
                Resource deployment
                         │
               Terraform desired state
                         │
             Terraform-owned StackSets
                 where fan-out needed
                         │
                         ▼
                   AWS resources

Runtime operations remain separate:

approved runtime contract
          │
          ▼
 aws-privileged-access
          │
          ▼
       AWS API
          │
          ▼
temporary mutation/session
          │
          ▼
evidence + governed reconciliation
```

```text
Terraform authority
        ≠
runtime authority
```

Wherever both planes touch the same AWS service, the boundary between them MUST be deliberately
specified — see [05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md).
