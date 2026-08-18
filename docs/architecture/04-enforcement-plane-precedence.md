---
status: normative
destination: aws-organization-governance
decided: 2026-08-17
---

# Enforcement-Plane Precedence

Baseline and control requirements are not assigned to a tool by category. Each requirement selects
the **highest-authority AWS-native enforcement mechanism that correctly expresses it**
([I-2](./00-governing-principles.md#i-2--enforcement-plane-principle)), via this precedence:

```text
Requirement
   │
   ▼
Organizations declarative policy?
   │
 YES ───────────────► use it
   │
  NO
   ▼
Service-native organization management?
   │
 YES ───────────────► use it
   │
  NO
   ▼
CloudFormation-native distributed resource?
   │
 YES ───────────────► Terraform-owned StackSet
   │
  NO
   ▼
Terraform/API implementation
with explicit lifecycle controls
```

## Preference 1 — AWS Organizations declarative policies

Where AWS provides a declarative policy for a security setting, prefer it over deploying
account-level configuration with Terraform or StackSets. Candidates currently include
Organization-controlled EC2 settings such as:

- VPC Block Public Access
- EC2 serial-console access
- AMI Block Public Access
- Allowed AMIs
- instance-metadata defaults/enforcement
- snapshot Block Public Access
- supported VPC encryption controls

S3 organization policies also support centralized S3 Block Public Access.

Rationale:

```text
Organization policy
      │
      ├── central authority
      ├── inheritance
      ├── new-account coverage
      ├── service-control-plane enforcement
      ├── prevents local override where enforced
      └── effective-policy reporting
```

This is preferable to reproducing the same state separately in every account.

**Trade-off rule.** A control on this plane enforces continuously at the service control plane and
offers no per-resource suppression window; runtime divergence may be intentionally prohibited
(`incident_divergence_supported = false`), and where permitted occurs only as an expedited
emergency change
([05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md#incident-divergence-may-be-unsupported-by-design)).
Selecting a higher-authority plane deliberately trades away incident-time flexibility. That
trade-off MUST be a recorded per-requirement decision in the capability matrix — never an
accident.

**Content authority.** Where a declarative policy's content is owned by another repository's
domain (e.g., Allowed AMIs sources are `aws-ami-security` domain knowledge), the enforcement
lives here but content authority follows the owning domain via the domain-contract pattern —
enforcement consumes pinned contract versions, never a moving branch
([I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)).

## Preference 2 — Service-native organization management

Where the AWS service itself supplies delegated administration, organization auto-enable, central
configuration, or equivalent organization integration, prefer that service-native mechanism.
Evaluate resource-by-resource for services such as Inspector, Security Hub, GuardDuty, CloudTrail,
Config, Backup, and other centrally managed security services.

Do not deploy account-local resources merely because StackSets can deploy them when an AWS
organization-native control already exists.

Configuration landing on this plane is owned by **`aws-security-services`**
([01-repository-boundaries.md](./01-repository-boundaries.md#aws-security-services));
`aws-organization-governance` retains trusted access and delegated-administrator designation, with
the domain-contract pattern between the two
([I-9](./00-governing-principles.md#i-9--domain-content-vs-organization-enforcement)).

## Preference 3 — Terraform-owned StackSets

Use service-managed CloudFormation StackSets when actual resources must exist in member
accounts/Regions and no superior Organizations/service-native mechanism exists. The Organizations
integration provides the desired lifecycle behavior:

```text
OU
 │
 ├── existing account
 ├── existing account
 │
 └── new account
         │
         ▼
 automatic StackSet deployment
         │
   all approved Regions
```

Terraform remains authoritative by creating and managing the StackSet, its targeting
configuration, and related governance:

```text
Git
 │
 ▼
Terraform
 │
 └── owns StackSet definition
          │
          ▼
   CloudFormation StackSet
          │
          ▼
 AWS Organizations targets
          │
          ▼
 member-account resources
```

CloudFormation is a distribution mechanism, not a second source of governance authority. Do not
introduce CloudFormation elsewhere merely for consistency. Service-managed StackSets do **not**
deploy to the management account — see [08-management-account.md](./08-management-account.md).

## Preference 4 — Direct Terraform/API implementation

Use direct Terraform or tightly governed API automation only when:

- declarative/service-native organization policy does not support the requirement, **and**
- CloudFormation/StackSets cannot represent it safely or reasonably.

## Terraform provider v6 — recorded distinction

```text
Region fan-out problem:
substantially improved by AWS provider v6
(resource-level `region` support)

Account fan-out problem:
still an architectural concern
(provider configurations cannot be generated;
cross-account access still requires per-account
provider configuration)
```

Neither limitation alone justifies the StackSet decision; the precedence above does.

## Capability matrix

The **capability matrix** — not this document — is the per-requirement authority for enforcement
plane selection. The authoritative matrix and its schema live in `aws-organization-governance`;
individual domain owners provide content/requirements. Its completion gates the org repository's
internal layout ([11-decision-register.md](./11-decision-register.md#od-13)); the template and
validation method live in [12-capability-validation.md](./12-capability-validation.md).

Columns:

```text
Requirement
Owning repository
AWS service
Global/regional
Organizations declarative policy?
Service-native organization control?
CloudFormation native resource?
Terraform resource?
Runtime API only?
management_account_applicability
Supports automatic new-account coverage?
exception/inheritance behavior
incident_divergence_supported
incident_divergence_mechanism
emergency_change_authority
Selected enforcement plane
```

Only requirements that reach the StackSet branch of the matrix may influence StackSet template
design.
