# aws-identity-access

> **Exploratory high-fidelity example.** This directory makes the proposed access-management
> experience concrete and inspectable before the real repository is frozen. Normative authority:
> [`../docs/architecture/`](../docs/architecture/README.md) and [`../CONTEXT.md`](../CONTEXT.md).
> Open questions and conflicts found while building it: [REVIEW.md](REVIEW.md).

This repository owns **durable access** — access that persists until explicitly changed through
a governed pull request. Its membership test: *does this access persist until someone removes
it?* If access **removes itself** (request → grant → expire), it belongs to
`aws-privileged-access`. If a role is coupled to one workload, it belongs to that workload's
repository.

## The two ways a human reaches AWS

| | Federated workforce (the normal path) | Exceptional IAM user |
|---|---|---|
| Identity source | Okta (groups SCIM-provisioned into IAM Identity Center) | Created directly in one AWS account |
| Entry point | **AWS access portal** | **IAM-user console sign-in page** |
| Access shape | group → permission set → account assignment → provisioned role → temporary session | user → group/policies → long-lived credentials |
| Governance | group files + assignment files here; membership in Okta | one exception file per user: owner, justification, security approval, review date, boundary |
| Walkthrough | [docs/federated-access.md](docs/federated-access.md) | [docs/exceptional-iam-users.md](docs/exceptional-iam-users.md) |

**Start here:** [how access is requested and changed](docs/requesting-access.md) · then the
three [end-to-end PR scenarios](docs/pr-scenarios.md) · and
[what does NOT belong here](docs/boundaries-and-counterexamples.md).

## Directory map

```text
aws-identity-access/
├── README.md                        ← you are here
├── CODEOWNERS                       ← approval boundaries (see docs/reviewer-guide.md)
├── REVIEW.md                        ← open design questions + architecture conflicts found
├── docs/
│   ├── requesting-access.md         ← how access is requested and changed (start here)
│   ├── federated-access.md          ← Okta → portal → session, end to end
│   ├── exceptional-iam-users.md     ← the exception path and its lifecycle
│   ├── reviewer-guide.md            ← what a CODEOWNER checks on each diff type
│   ├── boundaries-and-counterexamples.md ← what does NOT belong here, with examples
│   └── pr-scenarios.md              ← three end-to-end PR walkthroughs
├── inventory/
│   └── organization-inventory.fixture.yml  ← FIXTURE standing in for the org inventory
├── schemas/                         ← validation contracts (one per configuration kind)
├── configuration/
│   ├── defaults.yml                 ← single-level defaults; never access-granting fields
│   ├── identity-center/
│   │   ├── configuration/instance.yml       ← platform Regions (never a hierarchy)
│   │   ├── identity-source/                 ← Okta integration (console-only: desired + verified)
│   │   ├── bootstrap/procedures/            ← manual procedures for console-only controls
│   │   ├── groups/                          ← workforce group registry (membership lives in Okta)
│   │   ├── permission-sets/                 ← read-only, developer, billing, security-audit,
│   │   │                                      production-operator, administrator
│   │   └── assignments/<ou>/                ← standing assignments, one file per target
│   ├── trust-profiles/              ← every way a role may be assumed (security co-approved)
│   ├── boundaries/                  ← permission boundaries incl. the elevation ceiling
│   └── accounts/<account-name>/     ← account-resident IAM (names match the org inventory)
│       ├── roles/  ├── policies/  ├── users/  └── groups/
├── governance/runtime-mutations/    ← contracts this repo OWNS; aws-privileged-access executes
├── examples/invalid/                ← NON-DEPLOYABLE: what CI rejects, and why
├── tools/                           ← validator + executable proof (tools/README.md)
└── .github/workflows/validate.yml
```

## Rules the layout encodes

1. **`.yml`, one resource per file, filename = `name`** — mechanical path↔config agreement.
   (Assignment files are the carve-out: filename = the target `account`, or `_<label>` for
   multi-account/OU scopes; they hold N grants for one target.)
2. **Names, never IDs** (RD-06): accounts/OUs/Regions are referenced by inventory name; the
   name→ID binding lives only in the organization inventory. The single exception:
   `external_account_id` in a trust profile is *third-party* data.
3. **Deferred, never invalid** (RD-08): a reference to a `status: requested` account passes
   validation with a warning and deploys automatically once the account activates —
   see [the sandbox assignment](configuration/identity-center/assignments/nonproduction/sandbox-data-science.yml).
4. **Group principals** (RD-05): standing assignments use groups; the one USER-principal example
   is an explicit exception with justification, security approval, and expiry.
5. **Trust is concentrated**: roles may not carry raw trust documents; every way a role can be
   assumed lives in `trust-profiles/` under security co-approval.
6. **Exceptions are data**: IAM users/groups and USER assignments carry owner, justification,
   approval, and a review date that CI enforces.
7. **Durable ≠ temporary** (RD-07): delegation and elevation *definitions and ceilings* may live
   here (e.g. [`boundaries/elevation-ceiling.yml`](configuration/boundaries/elevation-ceiling.yml));
   their request→grant→expire *workflows* live in `aws-privileged-access`. Runtime requests,
   grants, and sessions are never in Git.
8. **AWS-generated principals are outputs**: `AWSReservedSSO_*` roles, service-linked roles, and
   Control Tower roles are never represented here (`defaults.yml` exclusions).

## Validate

```
python tools/validate.py        # zero errors expected; one deferred warning is intentional
python tools/test_validate.py   # proves valid examples pass and invalid examples fail
```

## Labels used throughout

- **Normative interpretation** — follows a written architecture rule (cited).
- **Illustrative choice** — this example had to pick something; flagged in [REVIEW.md](REVIEW.md).
- **Open decision** — deliberately unresolved (OD-xx in the decision register); not chosen here.
- **External dependency** — owned elsewhere (organization inventory, Okta, canonical contract schema).
- **Non-deployable** — `examples/invalid/`, the inventory fixture, and the seed
  runtime-mutation contract (`governance/runtime-mutations/session-revocation.yml` is
  `status: draft`: an authorization proposal, not authority in force).
