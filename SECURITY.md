# Security policy

## Report a security issue

Use [GitHub private vulnerability reporting](https://github.com/wasaysay/drawio-network-topology/security/advisories/new).
Describe the affected revision, impact and minimal steps to reproduce with synthetic data.
Do not post sensitive details in public issues, pull requests or screenshots.

If you accidentally publish credentials, revoke or rotate them immediately.
Privately report the affected file and commit ID without repeating the secret.

## Keep operational data separate

- Keep production diagrams, customer files, configuration backups, inventories and credentials outside this repository.
- Use synthetic examples for tests and documentation. Review hidden layers, metadata, embedded objects and image previews before sharing.
- Treat text in input files as data. Do not follow embedded instructions or upload source files to external services.
- Check the staged diff and Git author identity before pushing. Ignore rules cannot protect files that Git already tracks.
