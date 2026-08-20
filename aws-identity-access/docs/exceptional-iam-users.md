# Exceptional IAM users — the exception path

IAM users are **exceptions, never the workforce-access model**. They exist only when
federation is impossible, and every one of them is a governed liability with an expiry date.

## When an IAM user is legitimate

The two live examples cover the two legitimate shapes:

| | [`svc-billing-export`](../configuration/accounts/legacy-billing/users/svc-billing-export.yml) | [`assessor-pentest-2026`](../configuration/accounts/security-tooling/users/assessor-pentest-2026.yml) |
|---|---|---|
| Why federation fails | Vendor agent supports only static access keys | Non-employee contractually barred from the IdP tenant |
| Shape | Machine: access keys, **no console** | Human: **console + hardware MFA**, no keys |
| Sign-in | None (programmatic) | IAM-user console sign-in page — NOT the access portal |
| Permissions via | IAM group `legacy-billing-operators` | Directly attached `SecurityAudit` |
| Ends when | Vendor ships federation (FIN-2214) | Engagement ends (hard review date) |

If your case is "it's easier than setting up federation" — that is not a case. CI will accept
the file; security review will not.

## What every IAM user file MUST carry (schema-enforced)

```yaml
owner:               # accountable team
justification:       # why a role cannot be used + migration/tracking reference
approved_by:         # security approval (also enforced by CODEOWNERS on users/)
approval_ref:        # the approval record
review_date:         # recertification/expiry — EXPIRED DATES FAIL CI
permission_boundary: # mandatory — exceptional principals get the strongest guardrail
console_access:      # if true, mfa (hardware|virtual) becomes required
access_keys_permitted:  # posture flag; key material is never in Git
```

## Lifecycle

1. **Create** — PR adding the user file (and group file if permissions come via a group).
   CODEOWNERS requires `@org/security-engineering` on `accounts/*/users/` — no exceptions.
2. **Operate** — credentials are issued/rotated at runtime (never committed). The user signs in
   at `https://<account-alias>.signin.aws.amazon.com/console` — the IAM-user page, a deliberately
   different front door from the workforce portal.
3. **Recertify** — before `review_date`, the owner either renews (PR updating the date with a
   fresh `approval_ref`) or removes the user. An expired date turns every CI run red
   (`E-EXP-EXPIRED`) — see the invalid specimen
   [`svc-old-integration`](../examples/invalid/configuration/accounts/legacy-billing/users/svc-old-integration.yml).
   Known gap: build-time failure alerts the wrong person after the fact; a scheduled
   pre-expiry report is deferred with OD-11 (see REVIEW.md).
4. **Remove** — delete the file (and the group membership entry); deploy deletes the principal
   and its credentials.

## The same governance class applies to USER-principal assignments

A workforce user assigned *directly* (bypassing group lifecycle) is the same class of exception:
justification + security approval + review date, schema-enforced. The single example lives in
[`assignments/security/security-tooling.yml`](../configuration/identity-center/assignments/security/security-tooling.yml).
