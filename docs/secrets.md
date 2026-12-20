# Secrets and credentials policy

State on 2026-12-17.

- The project needs no long-lived secret. Workflows use the short-lived `GITHUB_TOKEN`, with read-only default permissions; a job that needs more (`security-events: write` for Scorecard) asks for it in its own workflow file.
- No key, token or password is stored in the repository. GitHub secret scanning and push protection are on and block a push that contains a known secret.
- No secret is printed to a log. A secret is passed as an environment variable or a file, never as a command argument.
- A release is a git tag signed with the maintainer's SSH key. The private key stays with its owner (in an ssh-agent or on a card), is never in the repository or in CI, and CI has no step that needs it. A lost or leaked key is replaced: the new public key goes into `docs/allowed_signers` in a commit that the previous key signed, and the old one is removed from the GitHub account.
- If a secret is ever needed: it is stored as a GitHub Actions secret, limited to one workflow, and rotated at least every 12 months and at once after any suspicion of a leak. A leaked secret is revoked first, then its use is searched for in the history.
- The maintainer's GitHub account holds the repository: its two-factor authentication must stay on.
