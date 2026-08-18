---
status: normative
destination: all
decided: 2026-08-17
---

# CODEOWNERS Model

CODEOWNERS boundaries correspond to authority boundaries
([I-7](./00-governing-principles.md#i-7--authority-ordering)): higher authority means stricter
review. Ownership below is expressed as roles; concrete team/individual mappings are assigned at
implementation.

## aws-organization-governance

- Default owners: cloud platform/governance.
- **Mandatory security co-approval** on SCP, RCP, declarative-policy, and delegated-administrator
  paths.
- OU-structure changes: consider two-approver rules.
- Highest-authority repository ⇒ strictest review in the estate; management-account-touching paths
  strictest of all ([08-management-account.md](./08-management-account.md)).

## aws-identity-access

- Default owner: identity platform team.
- Path-level overrides: identity-source/IdP configuration and permission boundaries require
  security co-approval; the IAM-user exceptions directory requires security approval without
  exception.
- Per-OU assignment directories MAY delegate to OU-level owners — the assignment layout exists
  per-OU/per-account precisely so CODEOWNERS path rules can express delegated authority. This is
  the safety valve against the central-bottleneck risk.

## aws-privileged-access

- Default owner: security operations.
- Break-glass paths require security leadership — **two named individuals, not a team alias**.
- Expiration/revocation automation requires security engineering.
- Nobody who can *request* elevation may solo-approve changes to the *controls* on elevation.

## aws-security-services

- Default owner: security engineering/operations for the relevant service domain.
- Domain-contract publication paths (content consumed by org enforcement) require security
  co-approval.
- CODEOWNERS strictness tier depends on the repository's authority rank —
  open, [OD-20](./11-decision-register.md#od-20). Until resolved, treat it at the stricter
  candidate tier.

## aws-ami-security

- Default owner: the AMI/platform-image team, with security co-approval on hardening policy and
  promotion gates (per the established AMI governance flow in
  [01-repository-boundaries.md](./01-repository-boundaries.md#aws-ami-security)).

## Cross-cutting rules

- **Runtime-mutation contract files** (`governance/runtime-mutations/*.yaml`) are approved by the
  CODEOWNERS of the repository that owns the resource
  ([05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#authority-model)) —
  never solely by the executing repository.
- **Pipeline and CI workflow definitions** carry the strictest owner set in every repository:
  editing the pipeline is editing the enforcement.
- **Domain-owned policy content** (e.g., Allowed AMIs sources): enforcement paths live in
  `aws-organization-governance`; content authority follows the owning domain via pinned domain
  contracts ([I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)).
- **Emergency changes are PR-based.** Expedited emergency organization-policy changes require an
  incident/change reference, resource-owner CODEOWNER approval, security approval, and audit
  evidence. There is no generic direct-to-main bypass
  ([05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#emergency-change--break-glass)).
- The account-vending write-back bot proposes only; branch protection ensures its PRs pass normal
  CODEOWNER approval ([06-account-lifecycle.md](./06-account-lifecycle.md#account-id-write-back-resolved)).
