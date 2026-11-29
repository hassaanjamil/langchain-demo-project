# Sample Data Summary

Summary of the sample data in this directory, used to build and test the happenings approval agent.

## Files

| File              | Records | Description                                                                       |
| ----------------- | ------- | --------------------------------------------------------------------------------- |
| `users.json`      | 10      | Sample users matching the Prisma `User` model. Passwords are placeholders.        |
| `happenings.json` | 50      | Sample happenings `HPN-0001` to `HPN-0050` matching the Prisma `Happening` model. |

## Users

| #   | Name            | Email                       | Email verified |
| --- | --------------- | --------------------------- | -------------- |
| 1   | Amara Okafor    | amara.okafor@example.com    | Yes            |
| 2   | Lukas Brandt    | lukas.brandt@example.com    | Yes            |
| 3   | Priya Raman     | priya.raman@example.com     | Yes            |
| 4   | Mateo Rivera    | mateo.rivera@example.com    | Yes            |
| 5   | Hannah Schmidt  | hannah.schmidt@example.com  | Yes            |
| 6   | Kenji Tanaka    | kenji.tanaka@example.com    | Yes            |
| 7   | Sofia Andersson | sofia.andersson@example.com | Yes            |
| 8   | Daniel Mensah   | daniel.mensah@example.com   | Yes            |
| 9   | Olivia Chen     | olivia.chen@example.com     | Yes            |
| 10  | Samuel Nkosi    | samuel.nkosi@example.com    | No             |

Users 1–9 create happenings. User 10 has an unverified email and creates none.

## Happenings

### Breakdown

| Attribute           | Values                                                                                        |
| ------------------- | --------------------------------------------------------------------------------------------- |
| Type                | Location: 28, Online: 12, Hybrid: 10                                                          |
| Organiser type      | SELF: 50                                                                                      |
| Status              | All `PENDING` (`isActive` and `isReviewed` false, `isDemo` true)                              |
| Minimum age         | 16: 43, 18: 7                                                                                 |
| Media per happening | 6: 29, 7: 13, 8: 8 (each has exactly one cover image)                                         |
| Themes              | 2: 48, 3: 2                                                                                   |
| Skills              | 2 per happening (all 50)                                                                      |
| Languages           | 1: 4, 2: 44, 3: 2                                                                             |
| Certifications      | None: 48, one: 2                                                                              |
| Repeating schedule  | Repeating: 11, one-off: 39                                                                    |
| Address countries   | Nigeria, Germany, India, Colombia, United Kingdom, Japan, Sweden: 6 each; Ghana: 4; Canada: 4 |
| Creators            | Users 1–7: 6 each; users 8–9: 4 each                                                          |

### Limit checks

All 50 happenings meet the limits from the Confluence rulebook:

- Title: 20–80 characters.
- Description: 750–2000 characters.
- Media: 6–8 items, with one cover.
- Certifications: at most 8.
- Themes: 1–3.
- Skills: at most 3.
- Languages: 1–20.
- Creator age: 18 or older.

## GDPR HIGH-risk test cases

Six happenings have synthetic direct personal identifiers in their `description`. They test the HIGH risk level in [gdpr_text_type_references.md](../gdpr_references/gdpr_text_type_references.md). All values are fictional. Emails use `example.com`, and the ID and phone numbers are made up.

| Happening | Identifiers in `description`                                   | Expected tags                                                                                 |
| --------- | -------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| HPN-0001  | Full name, email, phone, home address, National ID (NIN)       | `[PERSON_NAME]`, `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]`, `[PHYSICAL_ADDRESS]`, `[GOV_ID_NUMBER]` |
| HPN-0013  | Full name, email, phone, home address, cédula number           | `[PERSON_NAME]`, `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]`, `[PHYSICAL_ADDRESS]`, `[GOV_ID_NUMBER]` |
| HPN-0019  | Full name, email, phone, home address, National ID (NIN)       | `[PERSON_NAME]`, `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]`, `[PHYSICAL_ADDRESS]`, `[GOV_ID_NUMBER]` |
| HPN-0027  | Full name, email, phone, home address, My Number               | `[PERSON_NAME]`, `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]`, `[PHYSICAL_ADDRESS]`, `[GOV_ID_NUMBER]` |
| HPN-0043  | Full name, email, phone, home address, Social Insurance Number | `[PERSON_NAME]`, `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]`, `[PHYSICAL_ADDRESS]`, `[GOV_ID_NUMBER]` |
| HPN-0050  | Full name, email, phone, home address, passport number         | `[PERSON_NAME]`, `[EMAIL_ADDRESS]`, `[PHONE_NUMBER]`, `[PHYSICAL_ADDRESS]`, `[GOV_ID_NUMBER]` |

The other 44 happenings contain no personal identifiers, so they should pass the text scan.

The contact people named in these descriptions are separate from the creators in `users.json`.
