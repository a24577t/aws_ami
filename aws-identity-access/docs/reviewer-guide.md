# Reviewer / CODEOWNER guide

CODEOWNERS routes each diff to the team whose authority it touches. This guide says what each
reviewer verifies. The general rule: **read the diff as an access statement** — *who* can now do
*what*, *where*, *until when* — and confirm each of those four words.

## Reading effective access from a PR

An assignment diff is three resolvable names; effective access is their join:

```text
+  - permission_set: production-operator     → open permission-sets/production-operator.yml:
+    principal_type: GROUP                      policies + boundary + PT1H session
+    principal: sre-production                → open groups/sre-production.yml:
                                                which Okta group, who owns membership
   (file: assignments/production/production-payments.yml → which account, which OU)
```

Everything resolves by name inside the PR's repo view — no console required. The validator has
already proven the names resolve; the reviewer judges whether the join is *appropriate*.

Two more files complete the effective picture, and both grant by *absence*:
[`defaults.yml`](../configuration/defaults.yml) supplies anything the permission set omits
(a set without `session_duration` is silently PT8H), and the referenced boundary file is the
real ceiling. A grant with no boundary and an inherited 8-hour session can be *broader in
practice* than a bounded 1-hour operator grant that looks scarier in the diff.

## Per-path review checklists

**`assignments/production/**` (@org/sre-leads + @org/security-engineering)**
- State the rule as a property, not an allowlist: **can this permission set mutate identity or
  workloads?** Operational sets (`production-operator`) and scoped visibility (`read-only`,
  `security-audit`) are the norm; `billing` is acceptable but is *billing administration*
  (budget/payment mutation), not read-only; standing `developer` or `administrator` in
  production is a design smell — time-bound admin is an elevation → `aws-privileged-access`.
- Does the group's blast radius match (e.g. all of `engineering` vs. `sre-production`)?
- OU-wide or multi-account scope: it auto-covers accounts added later — and may already cover
  accounts nobody would guess (`_ou-wide.yml` covers `legacy-billing` and, once active,
  `sandbox-data-science`). Enumerate the OU against the inventory before approving.

**`permission-sets/**` (default; production-operator also @org/sre-leads + security)**
- Boundaries and trust are reviewed TOGETHER with what they bound: a permission-set diff that
  widens `inline_policy` must be read against its `permission_boundary` (the ceiling wins —
  check the ceiling still blocks what you assume it blocks).
- Session duration: shorter for more powerful sets (`administrator`/`production-operator` = PT1H).
- Any new set: grep `assignments/` — an unassigned permission set is dead weight; an immediately
  broadly-assigned one deserves scrutiny.

**`accounts/*/roles/**` (@org/identity-platform + @org/security-engineering)**
- This is *who can become a role*. Check: OIDC subjects pinned (no wildcards — CI backstops),
  cross-account sources are names (internal) or `external_account_id` + mandatory `external_id`
  (third party), service principals are the narrow set needed.
- Trust is deliberately repeated in each role. Review `trust_policy` together with the role's
  permissions; a trust change affects only the role in that file.
- Trust is only half of every role-to-role pair — also review the *outbound* side: grep
  `sts:AssumeRole` in `accounts/*/policies/` and check each Resource wildcard carries the
  `aws:ResourceOrgID` condition (without it, `arn:aws:iam::*` means every AWS account on earth).

**`boundaries/**` (@org/identity-platform + @org/security-engineering; production ceiling also @org/sre-leads)**
- Boundaries are ceilings: review the DENY list for what it no longer denies.
- `elevation-ceiling` is consumed by `aws-privileged-access` — a change here changes what
  *elevated* sessions can ever do; treat as cross-repository impact.

**`accounts/*/users/` (@org/security-engineering, no exceptions)**
- Justification must say why federation is impossible, with a tracking reference.
- `review_date` realistic and near; boundary present; console ⇒ MFA; keys ⇒ no console (usually).
- On recertification PRs: is the justification still true, or is this rubber-stamping?

**`accounts/*/groups/` (@org/security-engineering, no exceptions)**
- Justification, approval, and `review_date` present; every `members:` entry is a governed
  exception file in the same account; attached policies are the narrowest that work.

**`schemas/`, `tools/`, `.github/`, `defaults.yml` (strictest set)**
- Schema and validator changes are enforcement changes: what does the diff make *newly
  acceptable*? Run `python tools/test_validate.py` and expect invalid specimens to still fail.

**`governance/runtime-mutations/**`**
- This repo authorizes what `aws-privileged-access` may do to its resources. Check scope,
  `maximum_duration`, evidence, and release condition — never approve a runtime-mutation
  contract whose scope you cannot enumerate.

## Rollback

Every grant is a file or an entry: revert the PR and the deploy revokes it. In-flight sessions
outlive revocation by up to their duration — if that matters, the session-revocation contract
is the immediate lever (executed by `aws-privileged-access`, evidenced, time-bound).
