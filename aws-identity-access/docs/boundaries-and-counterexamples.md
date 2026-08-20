# What does NOT belong here

The repository's membership test is lifecycle + authority, not resource type. Three boundaries,
each with a live example on the near side and a documented counterexample on the far side.

## 1. Durable vs. temporary → `aws-privileged-access`

| Here (durable) | There (request → grant → expire) |
|---|---|
| `boundaries/elevation-ceiling.yml` — the maximum any elevated session can ever do | The elevation workflow itself: requests, approvals, grants, expiry (mechanism undecided — OD-05) |
| `governance/runtime-mutations/session-revocation.yml` — the *authorization contract* this repo grants | *Executing* a revocation during an incident |
| Standing assignment: `sre-production → production-operator` | "I need admin in production-payments for 2 hours" |
| Who *may* be delegated to / approve (durable policy, when defined) | An individual delegation or elevation happening |

Delegation and elevation are distinct (RD-07): delegation transfers existing authority between
principals; elevation grants authority beyond durable access. Both *run* in
`aws-privileged-access`; both may have durable ceilings and eligibility *defined* here.
Runtime requests, grants, and sessions are never in Git — in either repository.

## 2. Enterprise/shared vs. workload-local → workload repositories

**Belongs here — [`ci-deploy-broker`](../configuration/accounts/shared-services/roles/ci-deploy-broker.yml):**
the OIDC entry point every team's pipeline federates through. Shared capability, many consumers,
trust concentrated under security co-approval.

**Documented counterexample — `payments-deploy` (deliberately NOT in this repository):**
the deploy role inside `production-payments` that actually touches payments infrastructure.
It is coupled to one workload: its policy changes whenever the payments stack changes, its
lifecycle follows payments releases, and its natural reviewers are the payments team. It lives
in the payments workload repository under the `/workload-deploy/` path convention, which is how
[`deploy-broker-assume`](../configuration/accounts/shared-services/policies/deploy-broker-assume.yml)
targets it *by pattern* without owning it. The same applies to instance profiles, task roles,
IRSA/pod-identity roles, and service-linked roles.

Promotion rule: a workload role moves here when it becomes an enterprise capability
(threshold codified under OD-10 — still open).

## 3. This repository vs. `aws-organization-governance`

| Here | There |
|---|---|
| Permission sets, assignments, enterprise roles, boundaries, trust | SCPs/RCPs constraining everyone, OUs, the account inventory |
| Consumes the organization inventory (names) | Owns the inventory and the name→ID binding |
| Owns this repo's runtime-mutation contracts | Owns the canonical contract schema |

The guardrails *on this repository's own pipeline* (Tier-0) are also org-governance's:
this repo cannot self-escalate by editing its own deployment role.

## Not represented at all (outputs and runtime state)

- `AWSReservedSSO_*` roles — generated artifacts of permission sets
- Service-linked roles, Control Tower roles, StackSet execution roles
- Access keys, SCIM tokens, SAML metadata — credential material is never in Git
- Sessions, elevation grants, `pa-*` namespace objects — runtime state owned by
  `aws-privileged-access`
