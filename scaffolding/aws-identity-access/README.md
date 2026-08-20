# aws-identity-access (scaffold)

Scaffold for the `aws-identity-access` platform repository — durable access: IAM Identity Center,
permission sets and standing assignments, enterprise/shared IAM roles and policies, permission
boundaries, trust profiles, and exceptional legacy IAM users/groups. This directory mirrors the
future repository root; it migrates verbatim when the repository is created.

Normative model: [../../docs/architecture/](../../docs/architecture/README.md) — this repository
is bound by the governing principles (00), repository boundaries (01), configuration model (02),
region model (03), runtime-mutation contracts (05), Identity Center platform doc (07), and the
CODEOWNERS model (10).

## Identity rules

- **Configuration is YAML, `.yml` extension, one resource per file** (RD-04). JSON Schemas in
  [schemas/](schemas/) validate every file in CI.
- **Filename = resource name**: `<role-name>.yml` contains `name: <role-name>`; kebab-case;
  validation fails on disagreement. No generated identifiers (account IDs, ARNs) in paths or
  filenames.
- **Accounts are referenced by name only** (RD-06): `configuration/accounts/<account-name>/`
  matches the organization-inventory name exactly. Account IDs are resolved from the
  `aws-organization-governance` inventory at execution time and are never stored here.
  Validation fails on any name absent from the inventory; references to `status: requested`
  accounts are valid but deployment-deferred (RD-08).
- **No Region hierarchy** (03-region-model): Identity Center Regions are platform configuration
  in `configuration/identity-center/configuration/instance.yml`.

## Layout

```text
├── CODEOWNERS
├── governance/
│   └── runtime-mutations/          # contracts this repo OWNS (executed by aws-privileged-access)
├── schemas/                        # JSON Schemas (in YAML) validating configuration/
├── tools/                          # identity automation (I-10) and validation tooling
├── .github/workflows/              # CI: schema, path↔name, inventory, namespace checks
├── configuration/
│   ├── defaults.yml                # single-level merge; access-granting fields never defaulted
│   ├── trust-profiles/             # named, reusable trust patterns referenced by roles
│   ├── boundaries/                 # permission-boundary policies
│   ├── accounts/<account-name>/
│   │   ├── roles/                  # enterprise/shared roles deployed to that account
│   │   ├── policies/               # customer-managed policies
│   │   ├── groups/                 # EXCEPTIONAL (legacy)
│   │   └── users/                  # EXCEPTIONAL (legacy) — mandatory justification + review_date
│   └── identity-center/
│       ├── configuration/instance.yml
│       ├── identity-source/        # desired config + verification for console-only controls
│       ├── permission-sets/
│       └── assignments/<ou-name>/<account-name>.yml   # per-OU for CODEOWNERS delegation
└── bootstrap/procedures/           # manual ≠ unmanaged (doc 07)
```

## Rules encoded by validation

1. Schema validation of every `.yml` under `configuration/` and `governance/`.
2. Path↔name agreement (directory and filename vs. `name`/`account`/`ou` fields).
3. Inventory resolution: every account/OU reference exists in the org inventory contract.
4. Reserved namespaces: configuration MUST NOT define resources in runtime-owned namespaces
   (`reserved_namespaces` in [configuration/defaults.yml](configuration/defaults.yml)).
5. Exclusions: AWS-owned/generated roles are never represented or reconciled
   (`excluded_role_patterns` in defaults) — service-linked roles, `AWSReservedSSO_*` (generated
   artifacts of permission sets), Control Tower roles where present, StackSet execution roles.
6. Assignment principals are groups (RD-05); a USER principal requires an `exception` block with
   justification, review date, and security approval.
7. Runtime access requests, grants, and sessions are NOT represented in Git — only the policies,
   contracts, and workflow definitions that govern them.

All example files in this scaffold are placeholders (`# EXAMPLE`) — replace at adoption.
