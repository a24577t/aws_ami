# Three end-to-end PR scenarios

Each scenario shows: files changed, validation behavior, required reviewers, deployment
effect, what the end user sees, and rollback/removal.

---

## Scenario 1 — Grant a federated engineering group standing developer access

**Ask:** the new `data-engineering` team (Okta group `AWS-Data-Engineering`) needs developer
access to `dev-payments`.

**Files changed (one PR — atomicity rule):**

```diff
+ configuration/identity-center/groups/data-engineering.yml          (new group reference)
+ configuration/identity-center/assignments/nonproduction/dev-payments.yml   (new file)
   - permission_set: developer
     principal_type: GROUP
     principal: data-engineering
```

**Validation:** schema ✓; `dev-payments` resolves in the inventory (active) ✓; `developer`
permission set resolves ✓; `data-engineering` group file resolves ✓. Had the author typo'd
`dev-payment`, CI fails with `E-INV-UNKNOWN` before any human reads the PR.

**Reviewers (CODEOWNERS):** `@org/identity-platform` (default owner of `assignments/nonproduction/`
and `groups/`). Non-production, so neither SRE leads nor security are forced in — the delegated
tier absorbs routine grants.

**Deployment effect:** Terraform creates the account assignment; Identity Center provisions the
`AWSReservedSSO_developer_*` role into `dev-payments` (an output — nothing else changes in Git).

**End user sees:** members of `AWS-Data-Engineering` in Okta get a `dev-payments` tile with a
`developer` entry in the AWS access portal at next sign-in. Who gets it is an Okta membership
question; what it grants was this PR.

**Rollback/removal:** revert the PR → the assignment is deleted → the tile disappears; sessions
already open live out at most PT8H. New team members simply stop inheriting access the moment
the revert deploys.

---

## Scenario 2 — Add an internal shared IAM role and its allowed assumers

**Ask:** security platform needs its `evidence-collector` Lambda to also collect from
`shared-services`.

**Files changed (one PR):**

```diff
+ configuration/accounts/shared-services/roles/security-audit.yml
    trust_profile: cross-account-audit          # same profile: only evidence-collector may assume
    policies.managed: [arn:aws:iam::aws:policy/SecurityAudit]
~ configuration/accounts/security-tooling/policies/evidence-collector-assume.yml
    (no change needed — the grant targets role/enterprise/security-audit in every account
     by path convention; noted in the PR description for the reviewer)
```

**Validation:** schema ✓; `cross-account-audit` resolves ✓; its `sources[].role`
(`evidence-collector` in `security-tooling`) resolves ✓. The boundary is inherited from
`defaults.yml` (`enterprise-default`) — a merge-time behavior, not a validator check; the
reviewer confirms it (the guide's "grants by absence" rule).

**Reviewers:** `@org/identity-platform` (role file). Note what does NOT trigger: the trust
profile itself didn't change, so security co-approval isn't forced — the *allowed assumers*
were already governed. Widening the assumers (editing `cross-account-audit`) WOULD pull in
`@org/security-engineering`, and the reviewer guide tells them to grep the profile's blast
radius (now two roles carry it).

**Deployment effect:** a new `security-audit` role in `shared-services`, assumable only by
`evidence-collector` from `security-tooling` — role-to-role assumption, no human principal.

**End user sees:** nothing — automation access has no portal tile. Evidence collection starts
succeeding against `shared-services`; CloudTrail shows `AssumeRole` from the collector.

**Rollback/removal:** revert deletes the role; the collector's next assume fails closed.

---

## Scenario 3 — Create, then recertify, an exceptional native IAM user

**Ask:** the warehouse-management vendor's on-prem agent must push inventory files to S3 and
supports only static keys.

**PR 1 — create (files changed):**

```diff
+ configuration/accounts/legacy-billing/users/svc-warehouse-feed.yml
    justification: vendor agent supports only static IAM keys; migration tracked WMS-301
    approved_by: security-engineering       approval_ref: SEC-5010
    review_date: 2027-06-30                 permission_boundary: enterprise-default
    console_access: false                   access_keys_permitted: true
~ configuration/accounts/legacy-billing/groups/legacy-billing-operators.yml
    members: + svc-warehouse-feed
+ configuration/accounts/legacy-billing/policies/warehouse-feed-writer.yml   (narrow S3 write)
```

**Validation:** schema forces owner/justification/approval/review_date/boundary; group member
reference resolves; policy reference resolves; expiry in the future ✓.

**Reviewers:** `@org/security-engineering` — mandatory on `users/` and `groups/`, no exceptions.
The reviewer checklist asks: is federation truly impossible, and is the tracking reference real?

**Deployment effect:** IAM user + group membership + policy in `legacy-billing`. Keys are issued
at runtime by the owning team's rotation process — never in Git.

**End user sees:** nothing human-visible; the vendor agent authenticates with issued keys.
There is no access-portal presence and no console sign-in (console_access: false).

**PR 2 — recertify (eleven months later):** CI has NOT failed yet, but the owner's review is
due. The PR changes one line (`review_date: 2028-06-30`) plus a fresh `approval_ref`. Same
mandatory security reviewer. Had the date lapsed instead, every CI run would fail with
`E-EXP-EXPIRED` (specimen: `examples/invalid/.../svc-old-integration.yml`) until the user was
renewed or removed.

**Rollback/removal:** delete the user file and the `members:` entry (one PR); deploy deletes
the principal and invalidates its keys. The policy file may outlive it if other members remain.
