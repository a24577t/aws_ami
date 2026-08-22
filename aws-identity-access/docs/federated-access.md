# Federated workforce access — end to end

The normal way every employee reaches AWS. No IAM users, no long-lived credentials.

## The path

```text
Okta user (jsmith@example.com)
   │  member of Okta group "AWS-Engineering"        ← managed in Okta by group owners
   ▼
SCIM provisioning                                    ← console-configured; desired state in
   │                                                   identity-source/okta.yml, verified per
   ▼                                                   identity-source/verification.yml
IAM Identity Center group "engineering"              ← referenced by
   │                                                   configuration/identity-center/groups/engineering.yml
   ▼
Assignment file grants: engineering → developer      ← assignments/nonproduction/_ou-wide.yml
   │                     on the nonproduction OU
   ▼
Permission set "developer"                           ← permission-sets/developer.yml
   │  (PowerUserAccess + deny identity mutation, PT8H)
   ▼
Provisioned IAM role AWSReservedSSO_developer_<hash> ← OUTPUT — never in Git
   │  in each assigned account
   ▼
AWS access portal → temporary console/CLI session
```

## What the user sees

Signing in at the **AWS access portal** (`https://<org>.awsapps.com/start`), jsmith sees one
tile per account they can reach, and under each tile one entry per permission set — the portal
role name IS the permission set name. Because `_ou-wide.yml` is OU-scoped, jsmith's developer
access covers **every** nonproduction account, including ones nobody names day-to-day:

```text
dev-payments         dev-fulfillment      legacy-billing       production-payments
├── developer        ├── developer        ├── developer        └── read-only
└── (_ou-wide.yml)   └── (_ou-wide.yml)   └── (_ou-wide.yml!)      (production-payments.yml)

(sandbox-data-science joins this list automatically when the requested account activates)
```

The `legacy-billing` tile is the OU-wide trade-off made visible: an OU-scoped grant reaches
whatever the OU contains, now and later — see REVIEW.md Q2 and the reviewer guide's OU check.

To predict what a user sees: find their Okta groups → find the group files here → grep those
group names in `assignments/` → each (account, permission_set) pair is a portal entry. The
validator's reference checks guarantee every name in that chain resolves.

## Session properties

- Sessions are temporary and sized by the permission set's `session_duration`
  (`developer` PT8H; `production-operator` PT1H — production sessions are deliberately short).
- CLI access uses the same portal via `aws sso login`; identical durations apply.

## How this differs from everything else in this repo

- **Group membership** changes in Okta (owner-approved there) — no PR here. What changes HERE
  is what a group is *entitled to*, which is exactly what security review should gate.
- **More access than your groups grant** is an elevation → `aws-privileged-access`.
- **Non-humans** (CI, vendors, automation) never use this path — they get roles under
  `configuration/accounts/<account>/roles/` with an explicit trust policy in every role.
