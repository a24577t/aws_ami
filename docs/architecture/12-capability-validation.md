---
status: checklist
destination: aws-organization-governance
decided: 2026-08-17
---

# Capability Validation

Validation is **not** framed as "can StackSets implement our baseline?" It is:

> For each baseline requirement, what is the highest-authority native enforcement mechanism AWS
> currently provides?

The validation artifact is the **capability matrix**. The authoritative matrix and its schema
live in `aws-organization-governance`; individual domain owners provide content/requirements.
Completion gates the org repository's internal layout
([OD-13](./11-decision-register.md#od-13)).

## Capability matrix template

One row per baseline/control requirement:

| Column | Meaning |
|---|---|
| Requirement | The security requirement, stated tool-neutrally |
| Owning repository | Which of the five repositories owns this requirement's configuration |
| AWS service | Service(s) the control touches |
| Global/regional | Whether the setting is global or per-Region |
| Organizations declarative policy? | Available, and correctly expressive? |
| Service-native organization control? | Delegated admin / auto-enable / central config available? |
| CloudFormation native resource? | Native CFN type exists (no custom resource)? |
| Terraform resource? | Representable at the pinned provider? |
| Runtime API only? | Only expressible as a runtime operation? |
| management_account_applicability | Per policy type / mechanism — never assumed globally |
| Supports automatic new-account coverage? | New account in OU gets the control without pipeline action? |
| exception/inheritance behavior | Static per-OU/per-account exception and inheritance semantics |
| incident_divergence_supported | Whether authorized runtime divergence is possible at all ([05](./05-runtime-mutation-contracts.md#incident-divergence-may-be-unsupported-by-design)) |
| incident_divergence_mechanism | How divergence occurs where supported (suppression, expedited change) |
| emergency_change_authority | Who authorizes the expedited path for this control |
| Selected enforcement plane | Preference 1–4 outcome ([04](./04-enforcement-plane-precedence.md)) |

Only rows reaching the StackSet branch may influence StackSet template design.

## Remaining assumptions that could reverse an enforcement-plane selection

### CV-01
**Declarative-policy exception granularity per control.**
*Validate:* each candidate control's inheritance/exception semantics against real, known exception
cases (per-account, per-OU).
*Flip criterion:* a control whose exception model cannot express a legitimately needed exception
falls from preference 1 down the tree.

### CV-02
**Management-account applicability per management-policy type.**
*Validate:* for each policy type used, whether root attachment applies to the management account.
*Flip criterion:* a type that excludes the management account changes the
[08-management-account.md](./08-management-account.md) model for that control.

### CV-03
**GA status of each listed declarative control** — particularly the newest ("supported VPC
encryption controls", S3 org-level Block Public Access as an organization policy) — in the
organization's partition and enabled Regions.
*Flip criterion:* a non-GA item silently falls to preference 3/4; the matrix must record it
explicitly instead.

### CV-04
**Service-native auto-enable completeness and re-enable behavior.**
*Validate per service:* coverage of all enabled Regions including opt-in; backfill of existing
accounts; and whether the service automatically re-enables a deliberately suspended resource.
*Flip criterion:* a service that fights forensic suspension affects both the plane selection and
the contract's `incident_divergence` behavior.

### CV-05
**StackSet auto-deployment retain-on-removal and operation controls.**
*Validate:* delete-vs-retain behavior when an account leaves a targeted OU; available operation
controls for pausing/scoping deployments.
*Flip criterion:* insufficient controls push incident-sensitive resources from preference 3 to
preference 4, and directly constrain the quarantine contract design
([05](./05-runtime-mutation-contracts.md#quarantine-and-baseline-scope-resolved)).

### CV-06
**CloudFormation native coverage for the residual preference-3 set.**
*Validate:* only for requirements that actually reach the StackSet branch — does a native CFN
resource type exist, or would the template need Lambda-backed custom resources?
*Flip criterion:* custom-resource-heavy templates flip those rows to preference 4.

### CV-07
**Provider-pin support for the policy types and features used** (declarative policy types and S3
org BPA in `aws_organizations_policy`; `aws_iam_organizations_features`; Identity Center
resources).
*Flip criterion:* none — lack of support changes the *authoring* mechanics, not the enforcement
plane. An unsupported type would force interim API authoring inside the Terraform boundary, which
the matrix must record as a temporary, dated exception.

## Resolved — no longer open validation items

- Service-managed StackSets targeting the management account: **they do not** —
  [RD-02](./11-decision-register.md#rd-02).
- Identity Center organization-instance multi-Region capability: **additional-Region replication
  supported** subject to prerequisites — [RD-03](./11-decision-register.md#rd-03).
