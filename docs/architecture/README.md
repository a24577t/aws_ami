---
status: normative
destination: all
decided: 2026-08-17
---

# AWS Governance Platform — Architecture

This directory is the authoritative architectural model for a multi-repository AWS security
governance platform. It is **normative**: implementation must conform to these documents, and
changes to the model are made here by pull request before they are made anywhere else.

> **Staging-workspace notice.** This repository (`aws_ami`) is a design workspace, not one of the
> five platform repositories (`aws-organization-governance`, `aws-identity-access`,
> `aws-privileged-access`, `aws-security-services`, `aws-ami-security`). When the platform
> repositories are created, each document migrates to the repository named in its `destination`
> frontmatter. Documents marked `destination: all` define platform-wide rules and are extracted to
> a shared location chosen at migration time.

## Reading order

| # | Document | Destination | Purpose |
|---|----------|-------------|---------|
| 00 | [Governing principles](./00-governing-principles.md) | all | Platform invariants every other document must satisfy |
| 01 | [Repository boundaries](./01-repository-boundaries.md) | all | The four repositories and what belongs in each |
| 02 | [Configuration model](./02-configuration-model.md) | all | Human-readable paths, governed keys, generated identifiers |
| 03 | [Region model](./03-region-model.md) | all | Where Region is (and is not) a configuration dimension |
| 04 | [Enforcement-plane precedence](./04-enforcement-plane-precedence.md) | aws-organization-governance | How each security requirement selects its enforcement mechanism |
| 05 | [Runtime-mutation contracts](./05-runtime-mutation-contracts.md) | all | How runtime operations may diverge from desired state |
| 06 | [Account lifecycle](./06-account-lifecycle.md) | aws-organization-governance | Account inventory vs. vending/closure workflow |
| 07 | [Identity Center platform](./07-identity-center-platform.md) | aws-identity-access | Manageable vs. manual boundary; platform Region configuration |
| 08 | [Management account](./08-management-account.md) | aws-organization-governance | The account the platform's own guardrails cannot reach |
| 09 | [Tier-0 execution](./09-tier0-execution.md) | all | Terraform state, pipelines, and bootstrap as security infrastructure |
| 10 | [CODEOWNERS model](./10-codeowners-model.md) | all | Ownership boundaries that mirror authority boundaries |
| 11 | [Decision register](./11-decision-register.md) | all | Open and resolved owner decisions, with layout-blocking flags |
| 12 | [Capability validation](./12-capability-validation.md) | aws-organization-governance | The capability matrix and remaining assumptions that could reverse decisions |

## Document status values

- `normative` — binding architectural rules.
- `register` — decision tracking; open items gate the implementation steps they name.
- `checklist` — validation work that must complete before the decisions it feeds are frozen.

The decision register is the **sole architecture-decision authority** (RD-09). Parallel ADR files
are never maintained; if ADR-shaped files are ever needed, they are generated or migrated from
the register. The platform's ubiquitous language lives in the root
[CONTEXT.md](../../CONTEXT.md).

## Migration map

When the five platform repositories exist:

```text
aws-organization-governance  ← 04, 06, 08, 12 (+ canonical contract schema, capability matrix)
aws-identity-access          ← 07
aws-privileged-access        ← (execution machinery defined in 05)
aws-security-services        ← (domain scope defined in 01; preference-2 outcomes per matrix)
aws-ami-security             ← (distribution model defined in 03)
shared/platform location     ← 00, 01, 02, 03, 05, 09, 10, 11
```

Runtime-mutation *contracts* migrate to their resource-owning repositories per
[05-runtime-mutation-contracts.md](./05-runtime-mutation-contracts.md), regardless of where the
schema document itself lives.
