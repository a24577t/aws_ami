# How access is requested and changed

Every durable access change is a pull request against governed configuration. There is no
ticket queue that mutates AWS directly, no console change, no direct-to-main path — including
emergencies (emergency changes are expedited PRs with an incident reference; see the
architecture's emergency-change rule).

## Decision tree: where does my change go?

```text
I need...
│
├── ...access to an AWS account for my team (humans)
│     → an ASSIGNMENT: configuration/identity-center/assignments/<ou>/<account>.yml
│       (your team's Okta group → a permission set → the account)
│       For several accounts or a whole OU: one _<label>.yml file with
│       scope: accounts | ou — the "_" prefix is required by validation
│
├── ...a new kind of access no permission set expresses
│     → a PERMISSION SET: configuration/identity-center/permission-sets/<name>.yml
│       then an assignment that grants it
│
├── ...my Okta group to be assignable at all
│     → a GROUP REFERENCE: configuration/identity-center/groups/<name>.yml
│       (membership itself is managed in Okta, never here)
│
├── ...a role for automation/integration shared across teams
│     → a ROLE with inline TRUST POLICY (+ permissions): configuration/accounts/<account>/roles/,
│       with `trust_policy` directly in the role file
│
├── ...a role for one workload only
│     → NOT HERE — your workload repository (docs/boundaries-and-counterexamples.md)
│
├── ...temporary/elevated access (prod incident, one-off admin task, root task)
│     → NOT HERE — aws-privileged-access (request → grant → expire).
│       This repo only holds the durable ceilings (boundaries/elevation-ceiling.yml)
│
└── ...an IAM user (something cannot federate)
      → LAST RESORT — an exception file: configuration/accounts/<account>/users/<name>.yml
        (docs/exceptional-iam-users.md)
```

## The change lifecycle

1. **Author** — edit or add the `.yml` file(s). One resource per file; the atomicity rule means
   a role + its policy + its assignment can and should land in a single PR.
2. **Validate locally** — `python tools/validate.py` (same checks as CI).
3. **PR** — CODEOWNERS routes the diff to the right approvers automatically
   ([reviewer-guide.md](reviewer-guide.md) shows what they will check).
4. **CI** — schema, path↔name, inventory resolution (unknown = fail, requested = deferred
   warning), reference integrity, reserved namespaces, exclusions, expiry hygiene, ID scan.
5. **Merge → deploy** — the pipeline applies desired state. Deferred targets are skipped and
   activate automatically when the account's `account_id` write-back merges.
6. **Removal is the same motion in reverse** — delete the entry/file, same reviewers, deploy
   revokes. Note: revoking an assignment stops *new* sessions; an in-flight session lives until
   its duration expires. Cutting an active session immediately is a runtime mutation under
   [`governance/runtime-mutations/session-revocation.yml`](../governance/runtime-mutations/session-revocation.yml)
   (a `status: draft` seed contract in this example), executed by `aws-privileged-access`.

## What CI rejects (see `examples/invalid/` for live specimens)

- account/OU names not in the organization inventory (`E-INV-UNKNOWN`) — typos fail loudly
- USER-principal assignments without an exception block (`E-SCHEMA`)
- resources in the runtime-owned `pa-*` namespace (`E-NS-RESERVED`)
- raw account IDs copied into configuration (`E-ID-LITERAL`)
- roles carrying their own trust documents (`E-SCHEMA`)
- expired recertification dates (`E-EXP-EXPIRED`)
- filenames disagreeing with resource names (`E-NAME`)

A reference to a `status: requested` account is **not** rejected: it passes with a
`W-INV-DEFERRED` warning and deploys when the account activates (RD-08).
