---
status: normative
destination: aws-identity-access
decided: 2026-08-17
---

# Identity Center Platform

Not all IAM Identity Center configuration is Terraform-manageable. The boundary between
API-manageable and console-oriented configuration MUST be explicit, never tribal knowledge.

## Manageable vs. manual boundary

**API/Terraform-manageable** (verify against the pinned provider at implementation —
[CV-07](./12-capability-validation.md#cv-07)):

- permission sets and account assignments
- ABAC access-control attributes
- delegated-administrator registration
- several administrative capabilities

**Console-oriented / manual** (classify explicitly; re-verify periodically, since API coverage
gained later should shrink this set rather than persist as manual procedure):

- organization-instance enablement
- identity-source configuration (SAML IdP, SCIM provisioning and token rotation)
- MFA/authentication policy

## Manual does not mean unmanaged

```text
desired configuration
       +
CODEOWNER
       +
documented procedure
       +
evidence
       +
periodic verification
```

Manual-only controls are represented as governed configuration and evidence even when execution is
by hand.

## Directory shape

```text
identity-center/
├── configuration/
│   └── instance.tfvars
├── permission-sets/
├── assignments/
├── identity-source/
│   ├── desired-configuration
│   └── verification
└── bootstrap/
    └── procedures
```

Assignments are structured per-OU/per-account so CODEOWNERS path rules can express delegated
authority ([10-codeowners-model.md](./10-codeowners-model.md)).

## Platform Region configuration (resolved)

The organization instance supports a primary Region and replication to additional Regions,
subject to AWS prerequisites. This is a platform property, never an account/Region hierarchy
([03-region-model.md](./03-region-model.md#aws-identity-access--no-accountregion-hierarchy)):

```hcl
# identity-center/configuration/instance.tfvars

primary_region = "us-east-1"

additional_regions = [
  "us-west-2"
]
```

> Open decision: ownership of the manual/bootstrap procedures — who performs them, where evidence
> lives, and the revalidation cadence — [OD-08](./11-decision-register.md#od-08).
