# Rule: Data Contracts

## MUST
- Every Silver and Gold dataset MUST have a contract file in `contracts/`
- Contract files MUST follow the schema defined in `pdlc-data-contract-validation` skill
- Breaking contract changes MUST include a migration plan with consumer notification
- Contract version MUST be incremented on any schema change
- Contract validation MUST run in CI on every PR that modifies `contracts/` or transformations

## MUST NOT
- Gold datasets MUST NOT be created without a declared consumer
- Contract changes MUST NOT be merged without updating dependent transformation tests
- Contracts MUST NOT declare constraints that cannot be enforced at runtime

## SHOULD
- Bronze datasets SHOULD have minimal contracts (source schema documentation)
- Contract PRs SHOULD tag all listed consumers for review
- Contracts SHOULD declare freshness SLAs based on actual pipeline performance, not aspirational targets
