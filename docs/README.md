# Data

Sample data, reference guides, and scan instructions for the happenings approval agents.

## Structure

| Path                 | Description                                                                                    |
| -------------------- | ---------------------------------------------------------------------------------------------- |
| `configs/`           | Organisation and approval agent settings: `company.json`, `approval_agent.json`.               |
| `sampledata/`        | Sample data: `users.json` (10 users) and `happenings.json` (50 happenings), plus `summary.md`. |
| `gdpr_references/`   | GDPR reference guides for classifying and redacting image and text content.                    |
| `scan_instructions/` | Instructions for scanning happening images and text before publication.                        |

## Files

- **`configs/company.json`**: Organisation info, including the platform description.
- **`configs/approval_agent.json`**: Sets the rules used by the `happeningApproval` basic and scan checks.
- **`sampledata/users.json`**: Sample users. Passwords are placeholders, not real hashes.
- **`sampledata/happenings.json`**: Sample happenings, `HPN-0001` to `HPN-0050`. Creators are users 1–9, all aged 18 or older. Six records (`HPN-0001`, `HPN-0013`, `HPN-0019`, `HPN-0027`, `HPN-0043`, `HPN-0050`) include synthetic direct identifiers for GDPR HIGH-risk testing.
- **`sampledata/summary.md`**: Summary of the sample users and happenings, and the GDPR test cases.
- **`gdpr_references/gdpr_image_type_references.md`**: Image categories (for example portraits, CCTV), risk levels, and redaction actions.
- **`gdpr_references/gdpr_text_type_references.md`**: Text PII and special category data, with entity tags and redaction rules.
- **`scan_instructions/scan_happening_image.md`**: Guidelines for scanning happening images.
- **`scan_instructions/scan_happening_text.md`**: Guidelines for scanning happening text fields such as `title`, `description`, and `address`.
