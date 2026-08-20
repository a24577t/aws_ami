---
status: normative
destination: all
decided: 2026-08-17
---

# Runtime-Mutation Contracts

The API plane MUST never silently modify governed AWS configuration and rely on a desired-state
plane discovering the change later. Every authorized runtime divergence is covered by an explicit
**runtime-mutation contract**.

## Authority model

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

- The **resource-owning repository** defines the contract, approved by its CODEOWNERS.
- `aws-organization-governance` owns the **canonical contract schema**.
- `aws-privileged-access` supplies the execution machinery and MUST NOT independently authorize
  mutation of resources governed by another repository.

This preserves `resource authority ≥ runtime authority`
([I-5](./00-governing-principles.md#i-5--resource-authority--runtime-authority)).

Examples of contract ownership:

| Runtime surface | Contract owner | Executor |
|---|---|---|
| OU/account quarantine | `aws-organization-governance` | `aws-privileged-access` |
| IAM role session-revocation attachment | `aws-identity-access` | `aws-privileged-access` |
| Temporary elevation grant | owner follows the elevation mechanism ([OD-05](./11-decision-register.md#od-05)) | `aws-privileged-access` |
| `AssumeRoot` task session | `aws-organization-governance` (capability) | `aws-privileged-access` (invocation) |
| Break-glass activation | `aws-privileged-access` | `aws-privileged-access` |

**Classification rule** ([OD-19](./11-decision-register.md#od-19), resolved — the criterion is the
**desired-state relationship**, never the initiation mode):

- **Domain automation** establishes, maintains, or operates within the repository's governed
  desired state and declared operational envelope.
- **Contracted privileged runtime execution** intentionally causes or preserves divergence from
  desired state — regardless of whether initiation is human or automated.

An automated forensic suspension of a governed GuardDuty detector is therefore a runtime
mutation: its contract belongs to `aws-security-services`; execution goes through
`aws-privileged-access`. This resolves the boundary deterministically while preserving
[I-5](./00-governing-principles.md#i-5--resource-authority--runtime-authority) and
[I-10](./00-governing-principles.md#i-10--automation-resides-with-its-authority).

## Contract convention

Contracts are standardized files in the resource-owning repository:

```text
<owning-repo>/governance/runtime-mutations/<contract>.yml
```

(Extension per the platform format rule, [RD-04](./11-decision-register.md#rd-04).)

The canonical schema lives in:

```text
aws-organization-governance/governance/schemas/
```

Each contract MUST identify:

```text
resource owner
execution owner
scope
operation
approval authority
incident-divergence behavior
maximum duration
evidence
reconciliation
release condition
```

`reconciliation` identifies the owning reconciliation plane (Terraform, CloudFormation/StackSets,
service-native mechanism) — reconciliation behavior follows that plane's model, not Terraform's by
default.

**Runtime access requests do NOT live in Git.** Contracts, policies, and workflow definitions are
Git-governed; individual requests, grants, and sessions are runtime data with evidence trails.

## Default lifecycle

```text
runtime mutation
      │
      ▼
detect expected divergence
      │
      ▼
preserve evidence
      │
      ▼
suppress conflicting reconciliation
      │
      ▼
security workflow completes
      │
      ▼
governed reconciliation
      │
      ▼
desired state restored/updated
```

The drift policy is **detect → alert → preserve evidence → governed reconciliation**, never
**detect → automatically overwrite**. Per the reconciliation invariant
([I-6](./00-governing-principles.md#i-6--reconciliation-invariant)), no reconciliation plane may
overwrite an active authorized runtime mutation — in particular, an apply or StackSet update MUST
never undo an active incident-containment action.

## Incident divergence may be unsupported by design

Contracts MUST support:

```yaml
incident_divergence:
  supported: false
```

Higher-authority enforcement planes may **intentionally prohibit runtime divergence**.
Preference-1 and preference-2 planes (declarative policies, service-native organization
management) enforce continuously at the service control plane and provide no per-resource
suppression window; for controls on those planes, divergence — where permitted at all — occurs
only as an expedited emergency change through the owning repository.

The capability matrix records each requirement's `incident_divergence_supported`,
`incident_divergence_mechanism`, and `emergency_change_authority`
([04-enforcement-plane-precedence.md](./04-enforcement-plane-precedence.md#capability-matrix)), so
the flexibility trade-off is chosen per requirement, never discovered mid-incident.

## Emergency change ≠ break-glass

These are distinct and MUST NOT be conflated:

**Expedited emergency change** — an accelerated *governed* change. Emergency organization-policy
changes remain PR-based with:

```text
incident/change reference
resource-owner CODEOWNER approval
security approval
audit evidence
```

There is **no generic direct-to-main bypass**.

**Break-glass** — out-of-band access when normal systems are unavailable (below).

## Quarantine and baseline scope (resolved)

- Common security baselines MUST target **stable organizational scope** rather than workload OUs
  where possible, so containment actions do not disturb baseline targeting.
- **Quarantine is additive, not a replacement baseline**: containment adds restrictive controls
  (e.g., policy attachment) on top of the existing baseline rather than substituting a different
  baseline context.
- Wherever OU movement could affect deployed controls, StackSet **retain-on-account-removal**
  behavior MUST be explicitly governed (validation: [CV-05](./12-capability-validation.md#cv-05)).

The quarantine contract in `aws-organization-governance` specifies the concrete mechanism within
these rules.

## AssumeRoot scope

`sts:AssumeRoot` is recorded as a **task-scoped privileged root operation**, not generalized root
access. It is restricted to AWS-supported task policies with short sessions.

```text
AssumeRoot ≠ arbitrary root shell/session
```

- Terraform (in `aws-organization-governance`) establishes centralized-root governance and
  permissions.
- `AssumeRoot` invocation is a runtime privileged operation through the API, surrounded by
  request, approval, evidence, and expiration.
- The privileged/root task catalog MUST be validated against AWS-supported task policies. Anything
  outside supported `AssumeRoot` operations belongs to the break-glass/root-recovery design.

## Break-glass

Architectural requirement:

> Break-glass must remain usable when GitHub, Terraform state, CI/CD, IAM Identity Center, or the
> normal privileged-access workflow is unavailable.

Break-glass MUST NOT depend exclusively upon the system it exists to recover, and it is a separate
out-of-band design — never a variant of the expedited emergency-change path. The mechanism is not
designed here ([OD-06](./11-decision-register.md#od-06)); the later design MUST identify:

```text
failure scenarios covered
independent authentication path
credential custody
minimum principals
approval/recovery process
CloudTrail/evidence behavior
post-use credential rotation
periodic verification/test
```

## Temporary privilege — the durable/runtime split

**Delegation and elevation are distinct** ([RD-07](./11-decision-register.md#rd-07)): delegation
transfers an existing authority from one principal to another; elevation grants a principal
additional authority beyond its durable access. Either may be temporary, but they require
different policy and approval semantics — defined per mechanism when
[OD-05](./11-decision-register.md#od-05) resolves.

Durable authorization constructs belong in Terraform:

```text
approved privileged role
permission boundary
trust relationship
maximum session policy
who may request it
who may approve it
```

An individual use of that authorization does not:

```text
User requests ProductionAdmin
        │
        ▼
request/change/incident reference
        │
        ▼
policy validation
        │
        ▼
approval
        │
        ▼
AWS API
        │
        ▼
temporary session
        │
        ▼
expiration
```

How the temporary grant materializes is deliberately open
([OD-05](./11-decision-register.md#od-05)); `aws-privileged-access` remains provider-neutral so
this choice cannot block repository layout
([01-repository-boundaries.md](./01-repository-boundaries.md#aws-privileged-access)).
