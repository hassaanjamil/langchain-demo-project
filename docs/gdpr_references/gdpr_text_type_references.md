# GDPR Text Data Classification & Redaction Knowledge Base

> **Purpose:** Structured reference guide defining text-based Personally Identifiable Information (PII) and Special Category Data regulated under the General Data Protection Regulation (GDPR), including entity tags and irreversible redaction rules for AI agents.

---

## 1. Core Legal Classification Rules

- **Personal Data (GDPR Art. 4(1)):** Any text string, identifier, or combination of attributes that directly or indirectly identifies a natural living person.
- **Special Category Data (GDPR Art. 9(1)):** Text revealing racial/ethnic origin, political opinions, religious/philosophical beliefs, trade union membership, genetic/biometric data, health status, or sex life/sexual orientation.
- **Singling Out Rule (GDPR Recital 26):** Text is NOT anonymous if an individual can still be identified by combining remaining indirect clues (e.g., rare job title + small company + city).
- **Irreversible Anonymization Standard:** Replace sensitive text with standardized semantic placeholders (e.g., `[PERSON_NAME]`) or solid block redactions (`████████`). Never use reversible encoding (like Base64) or predictable hashes without cryptographic salt management.

---

## 2. Text Categories & Entity Redaction Rules

### Direct Personal Identifiers

- **Legal Basis:** GDPR Article 4(1)
- **Risk Level:** `HIGH`
- **Target Entities:**
  - Full names, first/last names, initials, and unique aliases/usernames
  - Home addresses, postal codes, and precise geolocation coordinates
  - Personal email addresses and personal/work direct phone numbers
  - National IDs, passport numbers, Social Security/TIN numbers, driver's license numbers
- **Redaction Mapping:**
  - Name -> `[PERSON_NAME]`
  - Address -> `[PHYSICAL_ADDRESS]`
  - Email -> `[EMAIL_ADDRESS]`
  - Phone -> `[PHONE_NUMBER]`
  - Gov ID -> `[GOV_ID_NUMBER]`

---

### Indirect & Quasi-Identifiers (Contextual PII)

- **Legal Basis:** GDPR Article 4(1) & Recital 26 (Identifiability Test)
- **Risk Level:** `MEDIUM–HIGH`
- **Target Entities:**
  - Exact dates of birth (DOB)
  - Unique job titles combined with employer names (e.g., "VP of Legal at Acme Corp")
  - Vehicle license plate numbers or serial numbers of personal devices mentioned in prose
  - Free-text narrative clues that narrow identity to a single person in a known group
- **Redaction Mapping:**
  - Exact DOB -> `[DATE_OF_BIRTH]` (or generalize to decade/age bracket if analytical utility is needed)
  - Identifying Title/Org -> `[ROLE_TITLE]` at `[ORGANIZATION]`
  - Plate/Serial -> `[ASSET_IDENTIFIER]`

---

### Digital, Technical & Network Identifiers

- **Legal Basis:** GDPR Article 4(1) & Recital 30
- **Risk Level:** `MEDIUM–HIGH`
- **Target Entities:**
  - IPv4 and IPv6 addresses
  - MAC addresses, IMEI numbers, and hardware UUIDs
  - Cookie identifiers, session tokens, API keys tied to users, and internal CRM/customer IDs
- **Redaction Mapping:**
  - IP Address -> `[IP_ADDRESS]`
  - Device/Cookie/Session ID -> `[TECHNICAL_IDENTIFIER]`
  - Account/Customer ID -> `[ACCOUNT_ID]`

---

### Financial & Employment Records

- **Legal Basis:** GDPR Article 4(1), Article 32, & Article 88
- **Risk Level:** `CRITICAL`
- **Target Entities:**
  - Bank account numbers, IBANs, SWIFT/BIC codes, and credit/debit card numbers (PAN/CVV)
  - Individual salary figures, tax filings, and credit scores
  - Employee disciplinary records, performance evaluations, and HR grievances
- **Redaction Mapping:**
  - Bank/Card Details -> `[FINANCIAL_ACCOUNT]`
  - Salary/Tax Data -> `[FINANCIAL_AMOUNT]`
  - HR Evaluation/Notes -> `[REDACTED_HR_RECORD]`

---

### Special Category Text Data

- **Legal Basis:** GDPR Article 9(1)
- **Risk Level:** `CRITICAL`
- **Target Entities:**
  - Medical diagnoses, symptoms, prescriptions, disability accommodations, and sick-leave reasons
  - Statements revealing religious beliefs, dietary restrictions tied to faith, or religious holidays
  - Political party affiliations, voting history, or political opinions
  - Trade union membership status or union activity
  - Racial/ethnic origin or sexual orientation references
- **Redaction Mapping:**
  - Medical/Health -> `[HEALTH_DATA]`
  - Religion/Beliefs -> `[RELIGIOUS_DATA]`
  - Political/Union -> `[POLITICAL_OR_UNION_DATA]`
  - Ethnicity/Orientation -> `[PROTECTED_ATTRIBUTE]`

---

### Criminal Offenses & Legal Proceedings

- **Legal Basis:** GDPR Article 10
- **Risk Level:** `CRITICAL`
- **Target Entities:**
  - Criminal convictions, arrest records, ongoing investigations, and background check flags
- **Redaction Mapping:**
  - Criminal/Legal Status -> `[REDACTED_LEGAL_RECORD]`

---

## 3. Agent Execution Guardrails & Edge Cases

1. **Co-reference Resolution:** If a person is named once (`"Sarah Jenkins"`) and later referred to by nickname (`"Sarah"`), initials (`"S.J."`), or unique role (`"the complainant"`), the agent must redact **all** linked references consistently (`[PERSON_1]`).
2. **Third-Party Data in DSARs:** When preparing documents for a Data Subject Access Request (GDPR Art. 15), preserve the requester's own text while redacting all names and identifiers belonging to _other_ individuals (witnesses, coworkers, customers) mentioned in the same text.
3. **Structured vs. Unstructured Text:** Scan both narrative paragraphs and structured payloads (JSON keys, CSV cells, SQL dumps, email headers, URL query parameters containing `?email=` or `?user=`).
4. **Exemptions (Do Not Redact):**
   - **Deceased Persons (Recital 27):** GDPR applies only to living individuals (unless local national law extends protection).
   - **Purely Corporate Data (Recital 14):** Generic company registration numbers, `info@company.com` addresses, and corporate street addresses are not personal data unless they identify a sole trader/individual.
