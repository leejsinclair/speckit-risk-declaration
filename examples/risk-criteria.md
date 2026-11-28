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
| financial_calculation | Elevated | Known-value regression tests; boundary and rounding tests; independent methodology review | tech-lead, domain-finance |
| sensitive_information | | Data exposure tests; logging review; access-control verification | security, data-owner |
| authentication_authorization | Elevated | Permission matrix tests; negative access tests | security |
| data_lifecycle | Elevated | Deletion scope tests; backup and recovery verification | data-owner, tech-lead |
| external_integration | Elevated | Contract tests; timeout and retry tests | tech-lead, operations |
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
| data-owner | Owner of the affected customer data |
| operations | On-call / operations representative |

## Decision log

| Date | Change | Rationale | Decided by |
|------|--------|-----------|------------|
| 2026-11-14 | Created from extension defaults | Initial criteria | speckit.risk.assess (defaults) |
| 2026-11-20 | Fee, authorisation, data lifecycle and external integration changes are at least Elevated | Two incidents in 2026 traced to under-reviewed changes | Team lead |
