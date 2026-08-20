# bootstrap/procedures/

Documented manual procedures for console-only Identity Center controls
(docs/architecture/07-identity-center-platform.md): organization-instance enablement,
identity-source (SAML) configuration, SCIM provisioning and token rotation, and MFA policy.

Manual does not mean unmanaged. Each procedure here MUST define:

```text
desired configuration        (configuration/identity-center/identity-source/)
CODEOWNER                    (security co-approval — see /CODEOWNERS)
documented procedure         (one file per procedure in this directory)
evidence                     (recorded in identity-source/verification.yml)
periodic verification        (cadence per OD-08)
```

Ownership, evidence location, and revalidation cadence are open under OD-08
(docs/architecture/11-decision-register.md). Re-verify API coverage at each provider upgrade —
any control that gains an API moves out of this directory and into managed configuration.
