---
status: normative
destination: aws-organization-governance
decided: 2026-08-17
---

# Account Lifecycle

Account **inventory** is desired state; account **vending and closure** are irreversible,
lifecycle-sensitive workflows. The two are separate concerns.

## Inventory as desired state

The repository contains the account regardless of lifecycle stage:

```text
accounts/
└── production-payments/
    └── account.yml
```

Before vending, configuration represents lifecycle state:

```yaml
account_name: production-payments
account_id: null
status: requested
```

After vending completes and the write-back merges:

```yaml
account_id: "123456789012"
status: active
```

Downstream consumers MUST tolerate `status: requested` entries (no `account_id` yet).

## Deferred references (resolved)

A downstream reference to a `status: requested` account is **valid but deployment-deferred**
([RD-08](./11-decision-register.md#rd-08)):

- **Schema/CI:** pass — optionally warn. Only names **absent** from the organization inventory
  fail ([RD-06](./11-decision-register.md#rd-06)).
- **Plan/deployment:** omit or explicitly defer account-targeted resources; the account has no
  resolvable deployment target yet.
- **Activation:** the merged `account_id` write-back makes deployment eligible.
- A consumer that requires immediate resolution MUST report **"deferred"**, never **"invalid"**.

## Account-ID write-back (resolved)

Automation opens the repository change after successful vending. The automation MUST NOT merge
directly to the protected branch.

```text
account vending
      │
      ▼
AWS returns account ID
      │
      ▼
automation creates branch
      │
      ▼
updates account.yml
      │
      ▼
opens PR + evidence
      │
      ▼
normal CODEOWNER approval
      │
      ▼
merge
```

The bot is security-sensitive, but its authority is limited to **proposing** state, never
approving it. Its repository token/application permissions MUST be scoped to the minimum necessary
to create/update its proposal branch and PR.

Vended account IDs become governed configuration under the generated-identifier invariant
([02-configuration-model.md](./02-configuration-model.md#generated-identifier-invariant)) — they
are durable addressing identities.

## Vending and closure workflow

Creation and closure occur through a specifically governed workflow, not ordinary Terraform
lifecycle:

- Account destruction/closure MUST NOT occur as an incidental consequence of Terraform
  refactoring or state removal. Every account resource carries `prevent_destroy`-class
  protection, and closure requires its own explicit authority.
- The vending **layout is implementation-neutral**: if Control Tower is already present in the
  target estate, the workflow integrates with it; Control Tower is not introduced solely for this
  platform ([OD-01](./11-decision-register.md#od-01), resolved as policy).
- The vending workflow's implementation and the closure authority are open —
  [OD-02](./11-decision-register.md#od-02). Vending and write-back automation reside in
  `aws-organization-governance`
  ([I-10](./00-governing-principles.md#i-10--automation-resides-with-its-authority)).
