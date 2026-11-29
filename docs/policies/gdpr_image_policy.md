# GDPR Image Classification & Redaction Reference Guide

> **Purpose:** Structured knowledge base defining visual categories regulated under the General Data Protection Regulation (GDPR), target Personally Identifiable Information (PII), and mandatory anonymization standards.

---

## 1. Portraits, Crowd & Street Photography

- **Legal Basis:** GDPR Article 4(1) (Personal Data) & Article 9 (Biometric Data, if processed for facial recognition)
- **Risk Level:** `HIGH`
- **Examples:** Event photography, street photography, marketing photos, workplace team shots.
- **Target Identifiers:**
  - Clear frontal or partial facial features
  - Distinctive tattoos, scars, or birthmarks
  - Employee name badges, ID lanyards, or unique uniforms
- **Required Redaction Action:**
  - Apply heavy Gaussian blur, solid pixelation, or synthetic face replacement to all non-consenting subjects.
  - Mask identifying nametags and unique body markings.

---

## 2. CCTV & Surveillance Footage

- **Legal Basis:** GDPR Article 4(1) & Article 15 (Right of Access / DSAR compliance)
- **Risk Level:** `HIGH`
- **Examples:** Retail security cameras, office building entrances, warehouse monitoring, public transit cameras.
- **Target Identifiers:**
  - Bystanders, customers, and uninvolved employees
  - Distinctive gait, clothing, or time-stamped movement patterns
- **Required Redaction Action:**
  - Mask all third-party individuals before releasing footage for Data Subject Access Requests (DSARs) or external investigations.

---

## 3. Vehicle & Dashcam Imagery

- **Legal Basis:** GDPR Article 4(1) (Indirectly identifiable data traceable via public/insurer registries)
- **Risk Level:** `HIGH`
- **Examples:** Dashcam clips, parking enforcement photos, autonomous vehicle training datasets, street-view mapping.
- **Target Identifiers:**
  - Front and rear vehicle license plates
  - Commercial fleet vehicle tracking numbers
  - Visible drivers or passengers inside vehicle cabins
- **Required Redaction Action:**
  - Detect and apply opaque bounding-box blur or solid blackout over all registration plates and cabin occupants.

---

## 4. Identity & Financial Documents

- **Legal Basis:** GDPR Article 4(1) & Article 32 (Security of Processing)
- **Risk Level:** `CRITICAL`
- **Examples:** Scans or photos of passports, national IDs, driver's licenses, utility bills, bank statements, signed contracts.
- **Target Identifiers:**
  - Full names, dates of birth, and home addresses
  - Passport/ID numbers, Machine-Readable Zones (MRZ), and barcodes
  - Bank account numbers, IBANs, and handwritten signatures
  - ID portrait photos
- **Required Redaction Action:**
  - Permanently black out and flatten pixels over all text fields, barcodes, portraits, and signatures.

---

## 5. Medical & Health Imagery

- **Legal Basis:** GDPR Article 9(1) (Special Category Data – Health & Genetic Data)
- **Risk Level:** `CRITICAL`
- **Examples:** X-rays, MRIs, clinical condition photos, prescription labels, hospital ward photos.
- **Target Identifiers:**
  - Burned-in patient names, dates of birth, or hospital IDs on scans
  - Visible medical conditions, prosthetics, or prescription details
  - Patient faces, tattoos, or hospital room/bed numbers
- **Required Redaction Action:**
  - Strip DICOM metadata and overwrite burned-in header text; mask all physical identifying features.

---

## 6. Digital Screen Captures

- **Legal Basis:** GDPR Article 4(1)
- **Risk Level:** `MEDIUM–HIGH`
- **Examples:** Bug report screenshots, CRM/ERP dashboard captures, customer support chat logs, email threads.
- **Target Identifiers:**
  - Email addresses, usernames, and display names
  - Profile avatars and thumbnails
  - IP addresses, session tokens, and internal customer/employee IDs
- **Required Redaction Action:**
  - Run OCR detection and apply solid pixel-level redaction over all text identifiers and user avatars.

---

## 7. Residential & Property Photos

- **Legal Basis:** GDPR Article 4(1)
- **Risk Level:** `MEDIUM`
- **Examples:** Real estate listings, insurance claim photos, property inspection imagery, delivery confirmation photos.
- **Target Identifiers:**
  - House numbers combined with street signs
  - Family names on mailboxes or doorbells
  - Parked vehicles in driveways or visible people inside windows
- **Required Redaction Action:**
  - Blur house numbers, mailbox names, vehicle plates, and interior occupants.

---

## 8. Minors & Educational Media

- **Legal Basis:** GDPR Article 8 (Conditions applicable to child's consent) & Recital 38 (Specific protection for children)
- **Risk Level:** `CRITICAL`
- **Examples:** School event photos, playground monitoring, youth sports photography, nursery updates.
- **Target Identifiers:**
  - Faces and voices of minors
  - School uniforms, crests, or logos revealing location
  - Name tags, cubby labels, or artwork displaying full names
- **Required Redaction Action:**
  - Enforce strict default-deny; redact all faces, school crests, and name identifiers unless verified parental consent is attached.

---

## 9. Non-Visual Image Data (Metadata)

- **Legal Basis:** GDPR Article 4(1) & Article 25 (Data Protection by Design and Default)
- **Risk Level:** `HIGH`
- **Target Identifiers:**
  - EXIF GPS coordinates and altitude data
  - Exact capture timestamps and device serial numbers
  - Embedded unredacted preview thumbnails inside JPEG/TIFF headers
- **Required Redaction Action:**
  - Strip all EXIF, XMP, and IPTC metadata blocks and purge embedded header thumbnails prior to storage or export.

---

## Compliance Checklist for Redaction Execution

- [ ] **Comprehensive Coverage:** Confirm that all potential identifiers listed under each image category have been addressed and redacted appropriately.
- [ ] **Irreversibility:** Redaction must permanently overwrite underlying pixels (no semi-transparent overlays or reversible layers).
- [ ] **Flattening:** Output images must be flattened into a single raster layer.
- [ ] **Contextual Check:** Ensure subjects cannot still be identified via rare environmental cues (e.g., standing beside a named office door).
- [ ] **Metadata Purge:** Verify all EXIF/GPS headers are stripped post-redaction.
