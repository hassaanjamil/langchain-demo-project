# Data

Sample data and reference material for the happenings approval agents.

## Structure

| Path                  | Description                                                                                |
| --------------------- | ------------------------------------------------------------------------------------------ |
| `company.json`        | Organisation info, including the platform description.                                     |
| `approval-agent.json` | Configuration for the happening approval agent, including user and happening checks.       |
| `users.json`          | 10 sample users matching the Prisma `User` model.                                          |
| `happenings.json`     | 50 sample happenings matching the Prisma `Happening` model, submitted by the sample users. |
| `references/`         | GDPR reference guides for classifying and redacting image and text content.                |
| `scan-instructions/`  | Instructions for scanning happening images and text before publication.                    |
| `evals/`              | Evaluation datasets (currently empty).                                                     |
| `security/`           | Security-related data (currently empty).                                                   |

## Files

- **`company.json`**: Organisation info, including the platform description.
- **`approval-agent.json`**: Sets the rules used by the `happeningApproval` basic and scan checks.
- **`users.json`**: Sample users. Passwords are placeholders, not real hashes.
- **`happenings.json`**: Sample happenings, `HPN-0001` to `HPN-0050`. Creators are users 1–9, all aged 18 or older.
- **`references/gdpr-image-type-references.md`**: Image categories (for example portraits, CCTV), risk levels, and redaction actions.
- **`references/gdpr-text-type-references.md`**: Text PII and special category data, with entity tags and redaction rules.
- **`scan-instructions/scan-happening-image.md`**: Guidelines for scanning happening images.
- **`scan-instructions/scan-happening-text.md`**: Guidelines for scanning happening text fields such as `title`, `description`, and `address`.

Empty directories are not tracked by git, so `evals/` and `security/` will need a file before they are committed.
