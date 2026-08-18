---
status: normative
destination: aws-organization-governance
decided: 2026-08-17
---

# Management Account

The management account is the account the platform's own guardrails cannot reach: SCPs and RCPs do
not constrain it, and (resolved by capability validation) **service-managed CloudFormation
StackSets do not deploy stack instances into it**. It therefore requires an explicit baseline
model of its own.

## Baseline model

Do not assume every management-account baseline needs separate Terraform resources.

**First preference:** Organizations declarative policies attached at the root can apply to the
management account and remain the preferred control where supported. Applicability MUST be
verified **per policy type** via the capability matrix column `management_account_applicability`
([CV-02](./12-capability-validation.md#cv-02)) — never assumed globally.

**For controls not covered by declarative policies:**

```text
management account
      │
      ├── minimize deployed resources
      ├── separate baseline mechanism
      ├── highest CODEOWNER requirements
      └── dedicated evidence
```

The exact Terraform execution boundary for remaining management-account resources is an
implementation-architecture item and is deliberately not fixed here.

## Human controls are the only controls

Because the management account sits outside SCP/RCP reach, the pipeline and principals that
operate in it are constrained by nothing the platform deploys. Their controls are human:
the strictest CODEOWNERS in the estate ([10-codeowners-model.md](./10-codeowners-model.md)),
mandatory review, no standing credentials, and the Tier-0 execution rules in
[09-tier0-execution.md](./09-tier0-execution.md). This document states that explicitly so it is a
recorded property of the architecture, not a discovery.
