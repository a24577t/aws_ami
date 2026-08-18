---
status: normative
destination: all
decided: 2026-08-17
---

# Tier-0 Execution

The Terraform backend, pipeline identity, apply mechanism, provider versions, and approved plan
artifact are themselves security infrastructure. Whoever can write state, modify a plan between
plan and apply, or push to an auto-applying branch holds organization-wide escalation. Terraform
state and plans for these repositories are high-authority security assets.

## Bootstrap boundary

A dedicated bootstrap boundary covers:

```text
state account
state bucket/backend
KMS
pipeline role
OIDC trust
audit logging
apply approval
bootstrap imports
```

Bootstrap is circular by nature — Terraform needs the backend and roles that Terraform is supposed
to create. The one-time bootstrap procedure MUST be documented and its outputs imported;
undocumented, it becomes tribal knowledge in the most sensitive part of the platform.

## Execution rules

- **Apply from reviewed artifact.** An apply MUST execute the plan produced from reviewed code —
  never a plan regenerated from unreviewed state of the branch.
- **State backend** lives in a dedicated, locked account with encryption, versioning, and access
  logging. Which account, and its administration model, is open —
  [OD-03](./11-decision-register.md#od-03).
- **Pipeline principals** for `aws-identity-access` and `aws-privileged-access` are Tier-0
  credentials. `aws-organization-governance` provisions or guards them (e.g., RCP on their trust
  policies) so no repository can self-escalate by editing its own deployment role. The
  management-account principal has no technical guardrails at all —
  [08-management-account.md](./08-management-account.md).
- **Execution authority** — CI principal, approval gates, and whether organization-governance
  applies require two-person authorization — is open, [OD-04](./11-decision-register.md#od-04).
- **Version governance.** Terraform and provider versions are pinned; a provider upgrade in these
  repositories is a security-relevant change, not routine maintenance —
  [OD-09](./11-decision-register.md#od-09).

## Brownfield adoption

Existing organization resources (OUs, SCPs, accounts, permission sets) MUST pass through a
deliberate import/reconciliation phase before Terraform becomes authoritative. A half-imported
repository — where plan shows creates or destroys of resources that already exist — is the most
dangerous intermediate state this platform will pass through; it is sequenced deliberately, with
destroy-class operations blocked throughout.
