# Risk Criteria

Format: 1

## Classes

| Class | Definition |
|-------|------------|
| Low | Limited consequences; straightforward to detect and reverse. |
| Normal | Typical product or technical change with manageable consequences. |
| Elevated | Significant consequences affecting important functionality, data, security or operations. |
| Critical | Potential for substantial financial, regulatory, security, data or business harm. |

## Factor rules

| Factor | Minimum class | Default obligations | Roles |
|--------|---------------|---------------------|-------|
| financial_calculation | | Known-value regression tests; boundary tests; rounding tests; independent methodology review | tech-lead, domain-finance |
| sensitive_information | | Data exposure tests; logging review; access-control verification | security, data-owner |
| authentication_authorization | | Authentication and session tests; negative access tests; privilege escalation tests; role and permission matrix; cross-user access tests | security |
| data_lifecycle | | Backup and recovery verification; deletion scope tests; retention policy checks; migration testing; rollback or recovery strategy; data integrity validation | data-owner, tech-lead |
| external_integration | | Contract tests; failure handling tests; timeout and retry tests | tech-lead, operations |
| infrastructure_operations | | Configuration review; deployment validation; rollback verification | operations |
| security_trust_boundary | | | security |
| regulatory_obligation | | | tech-lead |
| architecture_change | | | tech-lead |
| availability_resilience | | | operations |
| customer_harm | | | tech-lead |

## Roles

| Role ID | Description |
|---------|-------------|
| tech-lead | Technical lead for the affected area |
| security | Security reviewer |
| domain-finance | Finance domain expert |
| data-owner | Owner of the affected data |
| operations | On-call or operations representative |

## Decision log

| Date | Change | Rationale | Decided by |
|------|--------|-----------|------------|
| 2026-11-28 | Created from extension defaults | Initial criteria | speckit.risk.assess (defaults) |
