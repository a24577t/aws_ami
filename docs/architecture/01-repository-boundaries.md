---
status: normative
destination: all
decided: 2026-08-17
---

# Repository Boundaries

The repository family is **frozen at five**, bounded by authority and lifecycle
([I-8](./00-governing-principles.md#i-8--boundaries-follow-authority-and-lifecycle)).
Repositories MUST NOT be created by AWS object type (roles, policies, users, groups, identity
providers).

```text
aws-organization-governance
aws-identity-access
aws-privileged-access
aws-security-services
aws-ami-security
```

## aws-organization-governance

Everything whose authority derives from the management account and applies *to* accounts rather
than *within* them. Its controls constrain the other repositories' pipelines.

- AWS Organizations, OUs, account inventory and account-to-OU placement
- SCPs, RCPs, and organization management policies (declarative, tag, backup, AI-services opt-out)
- Trusted-service access and **delegated-administrator designation** (the designation is org
  authority; the designated service's domain configuration belongs to
  [aws-security-services](#aws-security-services))
- Organization controls selected through the
  [enforcement-plane precedence](./04-enforcement-plane-precedence.md)
- Centralized root-management configuration (enablement; invocation belongs to
  `aws-privileged-access`)
- Regional account baselines (mechanism per requirement, per the precedence model)
- The **organization inventory** (accounts, OUs, `enabled_regions`) consumed by every downstream
  repository ([I-4](./00-governing-principles.md#i-4--organization-inventory-flows-downstream))
- The **canonical runtime-mutation contract schema**
  (`governance/schemas/` — [05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#contract-convention))
- The authoritative **capability matrix** and its schema
  ([12-capability-validation.md](./12-capability-validation.md))
- Guardrails on the other repositories' pipelines ([09-tier0-execution.md](./09-tier0-execution.md))
- Account vending/write-back automation (automation resides with the authority it exercises —
  [I-10](./00-governing-principles.md#i-10--automation-resides-with-its-authority))

## aws-identity-access

Everything that grants **durable** access. Membership test: *does this access persist until
someone removes it?*

- IAM Identity Center platform configuration ([07-identity-center-platform.md](./07-identity-center-platform.md))
- Permission sets and standing account assignments
- Enterprise/shared IAM roles and policies
- Permission boundaries (co-located with the roles they bound, preserving atomicity)
- Trust policies and standardized trust/naming conventions referenced by SCPs
- IdP integration metadata
- Exceptional legacy IAM users and groups — every entry MUST carry owner, justification, and a
  review/expiry date. IAM users/groups are exceptional, never the normal human-access model.
- Identity automation (domain automation: provisioning/sync within desired state)

## aws-privileged-access

Everything whose lifecycle is **request → grant → expire**. Membership test: *does this access
remove itself?*

The repository is **provider-neutral** — its layout does not depend on the undecided elevation/JIT
mechanism ([OD-05](./11-decision-register.md#od-05)):

```text
aws-privileged-access/
├── policies/          # who may request/approve; session ceilings
├── contracts/         # execution-side references to owning-repo mutation contracts
├── workflows/         # request → validation → approval → execution → expiration
├── providers/         # pluggable elevation mechanism integrations
├── revocation/        # expiration and revocation controls
└── evidence/          # evidence requirements and pipeline definitions
```

- Delegation and elevation workflows — **distinct concepts** ([RD-07](./11-decision-register.md#rd-07)):
  delegation transfers an existing authority from one principal to another; elevation grants a
  principal additional authority beyond its durable access. Either may be temporary; they carry
  different policy and approval semantics.
- `AssumeRole` / `AssumeRoot` invocation
  (scope: [05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#assumeroot-scope))
- Break-glass operations ([05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#break-glass))
- Expiration and revocation controls; privileged runtime automation
- Runtime-mutation **execution machinery**. The mutation **contracts** are owned by the
  resource-owning repositories and the **canonical schema** by `aws-organization-governance`
  ([I-5](./00-governing-principles.md#i-5--resource-authority--runtime-authority))

**Runtime access requests do NOT live in Git.** Requests, grants, and sessions are runtime data
with evidence trails; Git holds the policies, contracts, and workflow definitions that govern
them.

## aws-security-services

Domain configuration for centralized/delegated security services, administered from
delegated-administrator accounts:

- GuardDuty, Security Hub, Inspector, Config, Macie, IAM Access Analyzer, Security Lake, and
  other centrally managed security services (evaluated resource-by-resource)
- Service-native organization management configuration selected as preference 2 of the
  [enforcement-plane precedence](./04-enforcement-plane-precedence.md#preference-2--service-native-organization-management)
- Security-service automation (domain-plane)

`aws-organization-governance` retains trusted access, delegated-administrator designation,
Organizations policy types, and other organization-level enforcement. Between the two
repositories, the **domain-contract pattern** applies
([I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)): this
repository owns security content/intent; the org repository consumes immutable/pinned contract
versions for anything it enforces.

## aws-ami-security

- EC2 Image Builder infrastructure
- AMI recipes, hardening/security policy, scanning, promotion
- Account/Region distribution (the deliberate Region exception — [03-region-model.md](./03-region-model.md))
- AMI automation (build/scan/promote/distribute)
- Domain contracts consumed by org enforcement (e.g., Allowed AMIs sources —
  [I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement))

The AMI lifecycle is unchanged:

```text
AMI definition
     │
     ▼
PR
     │
     ▼
CODEOWNER
     │
     ▼
build
     │
     ▼
scan/test
     │
     ▼
approve
     │
     ▼
promote SAME artifact
     │
     ▼
regional distribution
```

Generated AMI IDs remain outputs, never input configuration
([02-configuration-model.md](./02-configuration-model.md#generated-identifier-invariant)).

## Workload-local rule

Workload-specific IAM stays with the workload repository unless it is an enterprise/shared
identity or governance construct: workload execution roles (instance profiles, Lambda/ECS task
roles, IRSA/pod-identity roles), service-linked roles, and resource policies coupled to workload
resources. Central *constraint* of these (SCP/RCP) is `aws-organization-governance`; their
*content* is local.

> Open decision: the promotion threshold that moves a workload role into `aws-identity-access` —
> [OD-10](./11-decision-register.md#od-10).

## Atomicity

A security change involving role + policy + assignment that shares one authority boundary MUST be
capable of remaining one atomic PR. If routine changes in one repository regularly require paired
changes in another, the seam is mis-drawn or the guardrails are written too narrowly — see the
coupled-change protocol decision ([OD-12](./11-decision-register.md#od-12)).

## Automation residency

Automation resides with the authority it exercises
([I-10](./00-governing-principles.md#i-10--automation-resides-with-its-authority)). There is no
central platform-automation repository initially:

```text
account vending / write-back   → aws-organization-governance
identity automation            → aws-identity-access
privileged runtime automation  → aws-privileged-access
security-service automation    → aws-security-services
AMI automation                 → aws-ami-security
```

Shared libraries may be extracted later without moving authority.

The classification criterion is the **desired-state relationship**
([OD-19](./11-decision-register.md#od-19), resolved): domain automation establishes, maintains, or
operates within the repository's governed desired state and declared operational envelope;
contracted privileged runtime execution intentionally causes or preserves divergence from desired
state — regardless of whether initiation is human or automated. Full rule:
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#authority-model).
