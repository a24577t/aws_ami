# REVIEW — open design questions and architecture findings

Produced while building this example. Recommendations here are proposals for
`docs/architecture/` dispositions; per instruction, no source document was edited.

## Normative interpretations (rule-backed, cited)

- `.yml`, one resource per file, schemas in `schemas/` — RD-04 / 02-configuration-model.
- Names not IDs; single binding in the organization inventory — RD-06 / I-4.
- Requested accounts: valid, deferred, never "invalid" — RD-08 (demonstrated live:
  `assignments/nonproduction/sandbox-data-science.yml`).
- Group principals; USER principals as schema-enforced exceptions — RD-05.
- IAM users/groups exceptional with owner/justification/review — 01-repository-boundaries.
- Delegation ≠ elevation; workflows in `aws-privileged-access`; durable ceilings may live
  here — RD-07 / 05-runtime-mutation-contracts.
- Identity Center Regions as platform property — RD-03 / 03-region-model.
- Manual-≠-unmanaged identity-source pattern — 07-identity-center-platform.
- Session-revocation contract owned here, executed by `aws-privileged-access` — I-5 / OD-16.

## Illustrative choices (had to pick something; disposition wanted)

| # | Choice made here | Why | Needs |
|---|---|---|---|
| I-a | Workforce **group registry** at `identity-center/groups/` | RD-05 makes groups the standard principal, yet no doc models them; without a registry, `principal:` is an unresolvable string | Add `groups/` to 07's normative directory shape |
| I-b | Assignment `scope: account \| accounts \| ou` with `_`-prefixed filenames for non-account scopes | The task requires multi-account and OU-selector variations; docs only describe per-OU *directories* | Disposition: are `accounts`/`ou` scopes permitted? See Q2 |
| I-c | Permission-set `inline_policy` as an **inline document** | The scaffold's cross-directory reference is unresolvable and semantically wrong (a permission-set inline policy is account-independent) | Correct the scaffold if it is kept |
| I-d | IAM-group membership declared **on the group only** | The scaffold's bidirectional user↔group lists can silently disagree | Convention note |
| I-e | Mandatory `permission_boundary` on IAM users | Exceptional principals otherwise had the weakest guardrail in the repo | Rule proposal |
| I-f | `pa-*` reserved namespace (lowercase) + `excluded_role_patterns` | Carried from the scaffold; nothing normative defines either | See Q4 |
| I-g | Unquoted YAML dates normalized to ISO strings by the validator | Authors will write `2027-02-28` unquoted; failing on YAML's date type is hostile | Validator convention |
| I-h | Inventory fixture consumed as **tracking** | OD-21 is open; something had to be runnable | OD-21 |

## Open questions

**Q1 — Fleet roles.** No mechanism exists for "this enterprise role in every account." The
per-account layout would mean N copies of `security-audit.yml`; scenario 2 adds account #2 by
copy. Options: role template + target list (mirroring assignment scopes), StackSet fan-out
(but identity is explicitly not baseline), or accept per-account files. Blocks nothing today;
becomes acute at ~10 accounts.

**Q2 — OU-scoped assignments are auto-expanding access.** `_ou-wide.yml` grants to every account
*later added* to the OU — vending an account into nonproduction silently grants `engineering`
developer access. That may be exactly the intent (paved road) or a privilege-creep channel.
Needs an explicit disposition, plus an interaction note with the vending workflow (OD-02).
AWS has no native OU-scoped assignment; tooling must expand it — which also means an OU move
*changes access* (quarantine interaction, same class as the StackSet/quarantine finding).

**Q3 — Group names have no immutability rule.** RD-06 makes account names immutable join keys;
nothing equivalent exists for Identity Center/Okta group names, yet assignments join on them.
An Okta group rename would strand `source.group` references undetectably (Okta is outside CI's
reach). Proposal: mirror RD-06 — group `name` immutable once referenced by an assignment;
`source.group` changes require identity-platform + security approval.

**Q4 — Reserved namespaces and exclusions have no normative basis.** `pa-*` and
`excluded_role_patterns` exist only in scaffolding and this example. If OD-05 materializes
elevation as Identity Center assignments, *something* must stop this repo's reconciliation
from deleting runtime grants — that something should be a dispositioned architecture rule
(likely a runtime-mutation contract naming the namespace), not a defaults-file convention.

**Q5 — Inventory transport (OD-21).** This example commits a fixture and reads it as tracking.
The real mechanism (pinned artifact? generated file? submodule?) changes CI reproducibility and
the deferred-activation flow (does activation require any PR here at all? — this example says no).

**Q6 — Trust profiles and boundary placement vs. doc wording.** 01-repository-boundaries says
boundaries are "co-located with the roles they bound", while this example (and the scaffold)
centralizes `boundaries/` and `trust-profiles/` for CODEOWNERS concentration. If "co-located"
means same-repo (preserving one-PR atomicity), the docs should say so; if same-directory, this
layout violates it deliberately and the trade-off (security review concentration) should win.

**Q7 — The defaults layer.** `defaults.yml` is not doc-authorized. Its value (uniform boundary,
session ceilings) is real; its risk (invisible effective config) is the classic one. If kept:
the "access-granting fields are never defaultable" rule deserves normative status.

**Q8 — Permission-set names are end-user UX.** The portal displays them verbatim. This example
uses kebab-case for path↔name consistency; if the organization wants `ReadOnly`-style display
names, the path rule needs a carve-out now, not after adoption.

**Q9 — `schema_version` has no migration story.** Every file pins `const: 1`; nothing defines
how version 2 rolls out.

**Q10 — Generated identity-object identifiers.** Permission-set ARNs, Identity Center group
IDs, and `AWSReservedSSO_*` role names are workflow-generated. By the generated-identifier
invariant they are outputs (none is a durable addressing key *for configuration*), but no doc
applies the invariant to identity objects explicitly. One sentence in 02-configuration-model
would close it.

**Q11 — Recertification alerting.** Expiry failing CI (`E-EXP-EXPIRED`) punishes the next
unrelated PR author, after the fact. Owners need a scheduled pre-expiry report (30/7-day
warnings). Deferred with OD-11; the validator deliberately ships the blunt check anyway.

**Q12 — Elevation ceiling residency needs one disambiguating sentence.**
01-repository-boundaries answers eligibility (its `aws-privileged-access` layout carries
`policies/ — who may request/approve; session ceilings`). The residual tension: 01 places
"session ceilings" there, while this repo holds `boundaries/elevation-ceiling.yml`. Defensible —
01 also places permission boundaries here, and the elevation ceiling is a *permission* ceiling,
not a session-duration cap — but the docs should say "permission ceilings (boundaries) in
aws-identity-access; session/duration ceilings and eligibility in aws-privileged-access"
explicitly.

**Q13 — Owner vocabulary needs a registry.** `owner:` values (7 distinct: security-operations,
platform-engineering, finance-operations, identity-platform, security-engineering,
sre-leadership, engineering-leadership) do not map onto the CODEOWNERS team aliases
(4 teams), and no schema constrains them — `sre-leadership` vs `@org/sre-leads` are the same
team under two names, and `session-revocation.yml` declares `approval_authority:
security-operations` while CODEOWNERS gates that file on `@org/security-engineering` (arguably
correct — runtime-execution approval vs. code approval are different acts — but the distinction
is nowhere stated). Proposal: a governed team registry file; `owner:`/`approved_by:` become
schema-validated references; adoption maps them to CODEOWNERS aliases.

**Q14 — Should standing `administrator` exist at all?** It is the weakest-governed powerful
object in the model: no permission boundary (permission-set schema requires no
boundary-exception the way the role schema does), assigned standing in two accounts. This
example mitigated with a strict CODEOWNERS line, but the architectural question — standing
admin vs. elevation-only admin (OD-05) — deserves an explicit disposition.

## Conflicts discovered

1. **Scaffold defect — permission-set `inline_policy`** modeled as a cross-directory reference
   into account policy dirs: unresolvable (account-independent object, account-scoped target)
   and semantically wrong. Fixed here (inline document); recommend fixing
   `scaffolding/aws-identity-access/schemas/permission-set.schema.yml` or retiring the scaffold
   in favor of this example.
2. **Scaffold defect — bidirectional IAM group membership** (`user.groups` + `group.members`)
   can disagree silently. Fixed here (group-side only).
3. **Doc wording tension** — boundary "co-location" (Q6).
4. **Doc gap** — 07's normative directory shape omits the workforce-group construct RD-05
   depends on (Q3, I-a).

## Post-build review findings (four-persona pass) — incorporated

An independent review (access requester / security reviewer / maintainer / auditor personas)
found and this build then **fixed**:

- **Elevation ceiling permitted escape to durable access** — an elevated session could create
  IAM users/keys or mutate Identity Center; now denied (`DenyEscapeToDurableAccess`).
- **`enterprise-default` didn't block create-role → attach-admin escalation** — deny list
  widened to `iam:Create*/Attach*/Put*/Update*/Delete*/PassRole`.
- **`session-revocation` scope excluded portal sessions** (`AWSReservedSSO_*` roles are outside
  `/enterprise/`) while three docs cited it for exactly those — scope/operation widened; draft
  status now labeled everywhere.
- **`billing` claimed "visibility" while attaching a write policy** — description corrected;
  reviewer guide's production check restated as a property, not a two-item allowlist.
- **OU-wide blast radius was understated** — `_ou-wide.yml` already grants `engineering`
  developer access in `legacy-billing` (the static-key exception account); the federated
  walkthrough and reviewer guide now show it.
- **Dangling `bootstrap/`** — created at 07's normative location
  (`identity-center/bootstrap/procedures/`), paths and CODEOWNERS aligned.
- **IAM groups lacked recorded approval** — `approved_by` now schema-required.
- **`policy.schema.yml` promised a wide-Allow check the validator lacked** — implemented
  (`E-POLICY-WIDE`) with an invalid specimen and test.
- **Outbound `sts:AssumeRole` wildcards spanned all of AWS** — `aws:ResourceOrgID` conditions
  added; reviewer guide now covers the outbound half of role-to-role pairs.
- Invisible-defaults reviewer trap (PT8H unbounded read-only vs PT1H bounded operator) —
  called out in the reviewer guide; grant descriptions completed; near-term expiry dates in
  valid examples pushed out so the reference artifact doesn't turn red by design.

**Residual gaps accepted in this example** (recorded, not fixed):

- Invalid specimens cover 8 of 16 validator codes; `E-YML`, `E-REGION`, `E-REF`, `E-EXCL`,
  `E-TRUST-SOURCE`, `E-TRUST-WILDCARD`, `E-DUP`, `W-REF-CMP` are implemented but not
  specimen-proven.
- `E-EXCL` is defense-in-depth only: schema name patterns already reject the uppercase/pathed
  AWS-generated names, so only `stacksets-exec-*` can reach it.
- The inventory fixture is CODEOWNERS-gated but not schema-validated (no `inventory.schema.yml`;
  the real contract's schema belongs to `aws-organization-governance` anyway — OD-21).
- Two field-naming conventions coexist, mirroring the AWS API (`managed_policies` flat on
  permission sets vs `policies:{managed,inline}` nested on principals; `session_duration`
  ISO-8601 vs `max_session_duration` seconds). Deliberate; a maintainer meets them cold.

## External dependencies

- **Organization inventory** — owned by `aws-organization-governance`; fixture here.
- **Canonical runtime-mutation contract schema** — owned by `aws-organization-governance`;
  `session-revocation.yml` is validated there, only parse-checked here.
- **Okta** — group existence/membership; outside CI's reach (Q3).
- **Elevation mechanism** — OD-05, deliberately not selected; only the ceiling is modeled.
