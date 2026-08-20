---
status: register
destination: all
decided: 2026-08-17
---

# Decision Register

Open owner decisions, with a **blocking** flag for those that must resolve before the affected
repository's internal layout (or a boundary rule) can freeze. The repository **family** itself is
frozen at five ([01-repository-boundaries.md](./01-repository-boundaries.md)). Resolved decisions
are retained with their dispositions; IDs are stable and never reused.

## Summary

| ID | Decision | Blocking | Status |
|----|----------|----------|--------|
| [OD-02](#od-02) | Account-vending implementation and closure authority | no | open |
| [OD-03](#od-03) | Terraform state account / Tier-0 backend ownership | no | open |
| [OD-04](#od-04) | Terraform execution principal and approval requirements | no | open |
| [OD-05](#od-05) | Elevation materialization / JIT mechanism | no | open |
| [OD-06](#od-06) | Break-glass implementation | no | open |
| [OD-07](#od-07) | Runtime-mutation reconciliation implementation | no | open |
| [OD-08](#od-08) | Identity Center manual/bootstrap ownership | no | open |
| [OD-09](#od-09) | Provider/Terraform version governance | no | open |
| [OD-10](#od-10) | Enterprise/shared IAM promotion threshold | no | open |
| [OD-11](#od-11) | IAM-user exception expiry and recertification | no | open |
| [OD-12](#od-12) | Cross-repository coupled-change protocol | no | open |
| [OD-13](#od-13) | Capability-matrix completion | **yes** (org-repo internal layout) | open |
| [OD-20](#od-20) | aws-security-services authority rank | no | open |
| [OD-21](#od-21) | Inventory-contract consumption model | no | open |
| [OD-22](#od-22) | Domain-contract pin propagation and revocation SLA | no | open |
| [OD-23](#od-23) | Evidence-store ownership | no | open |
| [OD-01](#od-01) | Control Tower | — | **resolved** |
| [OD-19](#od-19) | Runtime-operation classification criterion | — | **resolved** |
| [OD-14](#od-14) | Automation-code residency | — | **resolved** |
| [OD-15](#od-15) | Home for service-native security-service configuration | — | **resolved** |
| [OD-16](#od-16) | Runtime-mutation contract file convention | — | **resolved** |
| [OD-17](#od-17) | Organization-repo emergency-change path | — | **resolved** |
| [OD-18](#od-18) | Content-authority mechanism for domain-owned policies | — | **resolved** |
| [RD-01](#rd-01) | Account-ID write-back authority | — | **resolved** |
| [RD-02](#rd-02) | Service-managed StackSets vs. management account | — | **resolved** |
| [RD-03](#rd-03) | Identity Center organization-instance multi-Region | — | **resolved** |
| [RD-04](#rd-04) | Platform configuration format and extension | — | **resolved** |
| [RD-05](#rd-05) | Identity Center assignment principals | — | **resolved** |
| [RD-06](#rd-06) | Downstream account references | — | **resolved** |
| [RD-07](#rd-07) | Delegation vs. elevation | — | **resolved** |
| [RD-08](#rd-08) | Deferred references to requested accounts | — | **resolved** |
| [RD-09](#rd-09) | Decision register as sole decision authority | — | **resolved** |

## Open decisions

### OD-02
**Account-vending implementation and closure authority.** The governed workflow of
[06-account-lifecycle.md](./06-account-lifecycle.md): implementation mechanism (Control
Tower-integrated where present, per [OD-01](#od-01)), closure authority, and closure safeguards.
The vending *layout* is implementation-neutral, so this does not block layout.

### OD-03
**Terraform state account / Tier-0 backend ownership.** Select the dedicated security/state
account and its administration model ([09-tier0-execution.md](./09-tier0-execution.md)). The
chosen account joins the Tier-0 set.

### OD-04
**Terraform execution principal and approval requirements.** CI principal per repository, approval
gates, and whether `aws-organization-governance` applies require two-person authorization.

### OD-05
**Elevation materialization / JIT mechanism.** Deliberately open — do not prematurely select
between temporary Identity Center assignments, pre-provisioned elevated roles with brokered
approval, third-party JIT/PAM, or another controlled mechanism. Evaluate candidates against:

```text
native TTL
revocation guarantee
dependency availability
Identity Center integration
Okta/enterprise IdP integration
ServiceNow/change integration
credential exposure
CloudTrail evidence
emergency independence
operational complexity
```

**No longer layout-blocking**: `aws-privileged-access` is provider-neutral
([01-repository-boundaries.md](./01-repository-boundaries.md#aws-privileged-access)); the chosen
mechanism plugs into `providers/`. Note: if materialization is Identity Center assignments, expiry
has no native TTL — revocation is only as reliable as the automation enforcing it.

### OD-06
**Break-glass implementation.** Design per the requirement and checklist in
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#break-glass). A separate
out-of-band design, distinct from the expedited emergency-change path; must not depend
exclusively on the systems it recovers.

### OD-07
**Runtime-mutation reconciliation implementation.** The detection, evidence-preservation,
suppression, and governed-reconciliation machinery realizing
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#default-lifecycle).
Residency follows [I-10](./00-governing-principles.md#i-10--automation-resides-with-its-authority).

### OD-08
**Identity Center manual/bootstrap ownership.** Who performs console-only configuration, where
evidence lives, revalidation cadence
([07-identity-center-platform.md](./07-identity-center-platform.md)).

### OD-09
**Provider/Terraform version governance.** Pinning strategy and upgrade ownership. Provider
upgrades in these repositories are security-relevant changes
([09-tier0-execution.md](./09-tier0-execution.md#execution-rules)).

### OD-10
**Enterprise/shared IAM promotion threshold.** The codified trigger that moves a workload role
into `aws-identity-access` (prior working proposal: assumed by principals from two or more other
teams' workloads, or referenced in another repository's trust policy). Includes disposition of the
AMI pipeline's build/distribution roles (lean: AMI-repo-local — lifecycle follows the AMI
pipeline).

### OD-11
**IAM-user exception expiry and recertification.** Default expiry, recertification cadence, and
the owning reviewer for the exceptions register in `aws-identity-access`.

### OD-12
**Cross-repository coupled-change protocol.** Ordering, linking, and rollback convention for
changes that genuinely span repositories — defined before the first incident, not during it.

### OD-13
**Capability-matrix completion.** Ownership is resolved (authoritative matrix/schema in
`aws-organization-governance`; domain owners provide content/requirements —
[12-capability-validation.md](./12-capability-validation.md)). The remaining open work is
enumeration of the requirement list and per-row plane selection. **Blocking** for the *internal*
layout of `aws-organization-governance` (org-policies vs. StackSet templates vs. direct
baselines), not for repository boundaries.

### OD-20
**aws-security-services authority rank.** Where the repository sits in the authority ordering
([I-7](./00-governing-principles.md#i-7--authority-ordering)) — it wields delegated-admin power
over member accounts (e.g., org-wide detector configuration), which argues for stricter-than-
domain-repo treatment. Determines CODEOWNERS tier and whether privileged-access contracts may
target its resources.

### OD-21
**Inventory-contract consumption model.** Whether downstream repositories consume the
account/OU/`enabled_regions` inventory as **tracking** (always-current) or **pinned** versions
(with an auto-bump mechanism). [I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)
pins domain→enforcement contracts; the inventory is a different contract class and its model must
be specified explicitly, or new-account propagation and reproducibility rules are undefined.

### OD-22
**Domain-contract pin propagation and revocation SLA.** Pinned consumption
([I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)) introduces a
designed-in delay between a domain content change and its enforcement. For revocation-class
changes (e.g., removing a compromised AMI source from Allowed AMIs), define the propagation
mechanism (e.g., an auto-PR pin-bump bot on the [RD-01](#rd-01) pattern) and the maximum
propagation SLA.

### OD-23
**Evidence-store ownership.** Contracts require evidence, and workflows emit it, but which
account/repository owns the evidence store (log-archive account? `aws-security-services`?) and its
retention/access model is unassigned.

## Resolved decisions

### OD-01
**Control Tower — resolved as policy.** Control Tower does not block repository layout. If already
present in the target estate, integrate with it; do not introduce it solely for this platform.
Account-vending layout stays implementation-neutral
([06-account-lifecycle.md](./06-account-lifecycle.md)). Residual item: assess whether the target
estate has Control Tower (an estate fact, not an architecture decision).

### OD-14
**Automation-code residency — resolved.** Automation resides with the authority it exercises; no
central platform-automation repository initially; shared libraries may be extracted later without
moving authority. Mapping in
[01-repository-boundaries.md](./01-repository-boundaries.md#automation-residency).

### OD-15
**Home for service-native security-service configuration — resolved.** The repository family is
frozen at five: `aws-security-services` owns domain configuration for centralized/delegated
security services; `aws-organization-governance` retains trusted access, delegated-administrator
designation, and Organizations policy types
([01-repository-boundaries.md](./01-repository-boundaries.md#aws-security-services)).

### OD-16
**Runtime-mutation contract file convention — resolved.**
`governance/runtime-mutations/<contract>.yml` in the resource-owning repository (extension
amended by [RD-04](#rd-04)); canonical schema in
`aws-organization-governance/governance/schemas/`; required fields per
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#contract-convention).

### OD-17
**Organization-repo emergency-change path — resolved.** Expedited emergency change is distinct
from break-glass. Emergency organization-policy changes remain PR-based with incident/change
reference, resource-owner CODEOWNER, security approval, and audit evidence; no generic
direct-to-main bypass
([05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#emergency-change--break-glass)).

### OD-18
**Content-authority mechanism — resolved.** The domain-contract pattern
([I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)): domain
repositories own security content/intent; `aws-organization-governance` owns organization-level
enforcement and consumes immutable/pinned domain contract versions, never another repository's
moving main branch. Propagation mechanics remain open as [OD-22](#od-22).

### OD-19
**Runtime-operation classification criterion — resolved.** The criterion is the
**desired-state relationship**, not initiation mode (the human-vs-machine proposal was rejected as
insufficient: incident automation can be machine-triggered, while an operator can manually
initiate ordinary domain reconciliation). Canonical rule:

- **Domain automation** establishes, maintains, or operates within the repository's governed
  desired state and declared operational envelope.
- **Contracted privileged runtime execution** intentionally causes or preserves divergence from
  desired state, regardless of whether initiation is human or automated.

An automated forensic suspension of a governed GuardDuty detector is therefore a runtime
mutation: its contract belongs to `aws-security-services`; execution goes through
`aws-privileged-access`. This resolves the boundary deterministically while preserving
[I-5](./00-governing-principles.md#i-5--resource-authority--runtime-authority) and
[I-10](./00-governing-principles.md#i-10--automation-resides-with-its-authority). Rule recorded in
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#authority-model).

### RD-01
**Account-ID write-back authority — resolved.** Automation opens the repository change; it MUST
NOT merge to the protected branch. Bot proposes, never approves; minimum-scope token. Full flow in
[06-account-lifecycle.md](./06-account-lifecycle.md#account-id-write-back-resolved).

### RD-02
**Service-managed StackSets vs. management account — resolved.** They do **not** deploy stack
instances into the management account. Consequence: the explicit management-account baseline model
in [08-management-account.md](./08-management-account.md).

### RD-03
**Identity Center organization-instance multi-Region — resolved.** Replication of the
organization instance to additional Regions is supported subject to AWS prerequisites.
Represented as platform configuration, never an account/Region hierarchy
([03-region-model.md](./03-region-model.md), [07-identity-center-platform.md](./07-identity-center-platform.md)).

### RD-04
**Platform configuration format and extension — resolved.** Configuration files are YAML with the
`.yml` extension, platform-wide, across all five repositories. This amends the runtime-mutation
contract convention's extension ([OD-16](#od-16)) from `.yaml` to `.yml`. JSON Schemas in each
repository's `schemas/` directory validate configuration in CI; one resource per file
([02-configuration-model.md](./02-configuration-model.md#format)).

### RD-05
**Identity Center assignment principals — resolved.** Standing assignments use **group principals
only**. A user principal is exceptional and carries the same governance class as an IAM user:
justification, review/expiry date, and security approval, enforced by schema validation.

### RD-06
**Downstream account references — resolved.** Downstream repositories reference accounts (and OUs
and Regions) **by name only**; generated IDs are resolved from the organization inventory at
execution time. The name→ID binding lives in exactly one place — the org repository's
`account.yml`, maintained by the [RD-01](#rd-01) write-back flow. Account names are immutable once
active; a rename is a governed cross-repository change ([OD-12](#od-12)). CI validation fails any
reference to a name absent from the inventory; references to `status: requested` entries are
governed by [RD-08](#rd-08). Version pinning of the consumed inventory remains open under
[OD-21](#od-21).

### RD-07
**Delegation vs. elevation — resolved.** They are distinct concepts, both retained and documented
separately; neither is deprecated. **Delegation** transfers an existing authority from one
principal to another. **Elevation** grants a principal additional authority beyond its durable
access. Either may be temporary, but they require different policy and approval semantics.
Recorded in [CONTEXT.md](../../CONTEXT.md),
[01-repository-boundaries.md](./01-repository-boundaries.md#aws-privileged-access), and
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#temporary-privilege--the-durableruntime-split).

### RD-08
**Deferred references to requested accounts — resolved.** A downstream reference to a
`status: requested` account is **valid but deployment-deferred**. [RD-06](#rd-06) fails only names
**absent** from the organization inventory; a requested account is present in the inventory but
has no resolvable deployment target yet. Schema/CI: pass, optionally warn. Plan/deployment: omit
or explicitly defer account-targeted resources. Activation: the merged `account_id` write-back
makes deployment eligible. A consumer that requires immediate resolution MUST report
**"deferred"**, never **"invalid"**. Binding on every downstream consumer
([06-account-lifecycle.md](./06-account-lifecycle.md#deferred-references-resolved)).

### RD-09
**Decision register as sole decision authority — resolved.** This register is the sole
architecture-decision authority. Parallel ADR files are not created — they would duplicate
identifiers, status, rationale, and disposition. If repository creation later warrants ADR-shaped
files, they are migrated or generated from this register, never maintained alongside it.
