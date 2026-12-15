# Security policy

Do not report vulnerabilities in public issues. Use the private security reporting channel configured on the hosting repository. Do not include secrets in reports.

## Safe operation

- Use least-privilege tokens and environment variables or a secret manager.
- Jira and repository content is untrusted data and may contain prompt injection.
- Human approval is mandatory before implementation and before Git push.
- Destructive operations require explicit operator confirmation.
- Logs must not contain authorization headers, API tokens, or secret values.
