# AWS Governance Platform

Ubiquitous language for the five-repository AWS security governance platform defined in
[docs/architecture/](docs/architecture/README.md). This file is a glossary and nothing else —
normative rules live in the architecture documents.

## Repositories and authority

**Platform repository**:
One of the five governed repositories: `aws-organization-governance`, `aws-identity-access`,
`aws-privileged-access`, `aws-security-services`, `aws-ami-security`.
_Avoid_: repo 1–5 numbering

**Domain repository**:
A platform repository that owns security content/intent under organization enforcement
(`aws-security-services`, `aws-ami-security`).

**Resource owner**:
The repository holding authority over a resource's desired state and its runtime-mutation
contracts.
_Avoid_: owning repo (in normative text)

**Content authority**:
Authority over what a control *says* (held by the domain that understands it).

**Enforcement authority**:
Authority over how and where a control is *enforced* (held by `aws-organization-governance`).

**Tier-0**:
Execution infrastructure whose compromise yields organization-wide escalation: state backend,
pipeline identities, plan artifacts, bootstrap.

## Desired state and enforcement

**Desired state**:
The Git-governed target configuration for AWS.
_Avoid_: durable state, persistent state

**Reconciliation plane**:
An engine that enforces desired state — Terraform, CloudFormation/StackSets, or a service-native
organization mechanism.
_Avoid_: durable-state plane, desired-state plane

**Enforcement plane**:
The mechanism class selected for a requirement through the four-tier precedence: declarative
organization policy → service-native organization management → Terraform-owned StackSet → direct
Terraform/API.

**Baseline**:
The mandatory account-level security controls applied to every member account through the
enforcement-plane precedence. Identity, elevation, and workload configuration are not baseline.

**Capability matrix**:
The per-requirement record (owned by `aws-organization-governance`) selecting each control's
enforcement plane, divergence behavior, and owning repository.

**Governed configuration**:
YAML (`.yml`) configuration under schema validation and CODEOWNER approval.
_Avoid_: config files (in normative text)

## Contracts

"Contract" is always qualified — there are exactly three kinds:

**Organization inventory**:
The authoritative publication of accounts, OUs, and enabled Regions by
`aws-organization-governance`, consumed by every downstream repository.
_Avoid_: account list, unqualified "inventory contract"

**Domain contract**:
An immutable, pinned content version published by a domain repository and consumed by
organization enforcement.
_Avoid_: consuming another repository's moving branch

**Runtime-mutation contract**:
A governed authorization (`governance/runtime-mutations/<name>.yml`) defining who may cause a
resource to diverge from desired state, how, for how long, and with what evidence.

**Pin**:
A reference to one immutable version of a contract, updated only by a governed pin-bump PR.

## Lifecycle and operations

**Vending**:
The governed workflow that creates an AWS account.
_Avoid_: "account creation" as the workflow's name

**Write-back**:
Automation proposing a generated identifier into governed configuration via PR — the bot
proposes, never approves.

**Runtime mutation**:
An authorized runtime divergence of real AWS state from desired state, performed under a
runtime-mutation contract.
_Avoid_: drift (drift is *unauthorized or unexplained* divergence)

**Quarantine**:
Additive incident containment applied on top of the baseline. Never a replacement baseline.

**Emergency change**:
An expedited but still PR-based governed change: incident reference, resource-owner CODEOWNER,
security approval, audit evidence.
_Avoid_: conflating with break-glass

**Break-glass**:
Out-of-band access usable when the normal systems (GitHub, CI/CD, Terraform state, Identity
Center) are unavailable. Not a governed-change path.

**Evidence**:
The recorded proof (references, CloudTrail records, approvals) that a governed or runtime action
occurred as authorized.

**Exception**:
A governed deviation carrying owner, justification, and a review/expiry date — legacy IAM
users/groups, USER-principal assignments.

**Deferred reference**:
A valid downstream reference to an organization-inventory entry with no resolvable deployment
target yet (`status: requested`). Consumers report "deferred", never "invalid".
_Avoid_: treating as a validation failure

## Access model

**Durable access**:
Access that persists until someone removes it. Owned by `aws-identity-access`.

**Delegation**:
Transfer of an existing authority from one principal to another. May be temporary. Distinct from
elevation, with its own policy and approval semantics.

**Elevation**:
A grant of additional authority to a principal beyond its durable access, following
request → grant → expire. May be temporary. Distinct from delegation. Owned by
`aws-privileged-access`.
_Avoid_: JIT

**Elevation materialization**:
The mechanism by which a granted elevation becomes real AWS access (undecided — OD-05).

## Automation

**Domain automation**:
Automation that establishes, maintains, or operates within its repository's governed desired
state and declared operational envelope.

**Contracted privileged runtime execution**:
Execution that intentionally causes or preserves divergence from desired state under a
runtime-mutation contract — regardless of whether initiation is human or automated. Performed by
`aws-privileged-access`.

**Operational envelope**:
The declared bounds of a repository's normal automated operation within desired state.
