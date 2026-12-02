# Backup Policy

## Why this policy exists

The project must survive a system wipe, machine failure, or loss of access to any single machine or account. This GitHub repository is the durable, external source of truth. Local machines are disposable working copies.

## What is backed up here

- All design documents, checklists, and templates.
- Decisions and their rationale (in commit messages and document history).
- Reference material (e.g., the source transcript).

## What must never be committed

- Credentials, API keys, FIX logins, passwords, tokens.
- Account numbers or anything that identifies live accounts.
- Live order data or P&L records (personal financial data stays in local, encrypted storage).

Real values live in a local secret vault. Templates in `templates/` contain `<PLACEHOLDER>` markers only.

## Cadence

1. Update the repository the same day any material change happens: new decision, new document, template change, infrastructure change.
2. Each commit message states what changed and why.
3. After every push, verify the change is visible on GitHub (file present, commit listed). A backup that was never verified is not a backup.

## Restore procedure

1. Fresh clone of the repository on any machine.
2. Read `README.md`, then `docs/architecture.md` for the current design.
3. Re-provision infrastructure from `templates/vps-provisioning-checklist.md`.
4. Fill configuration templates from the secret vault; never copy secrets into git.
