# bootstrap/procedures/

Documented manual procedures for the console-only Identity Center controls
(architecture doc 07: manual does not mean unmanaged): organization-instance enablement,
identity-source SAML configuration and metadata exchange, SCIM provisioning and token rotation,
MFA policy.

Each procedure MUST pair with:

- desired state in [`../../identity-source/`](../../identity-source/) (e.g. `okta.yml`)
- a CODEOWNER gate (security co-approval — see `/CODEOWNERS`)
- evidence recorded in [`../../identity-source/verification.yml`](../../identity-source/verification.yml)
- periodic re-verification (cadence per OD-08; evidence destination per OD-23)

Any control that gains API/Terraform coverage leaves this directory and becomes managed
configuration. Procedure documents are placeholders in this example.
