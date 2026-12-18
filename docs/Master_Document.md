<!-- GENERATED FILE: edit docs/_src/master_en.md and docs/diagrams/*.mmd, then run python scripts/build_docs.py. -->


# Master Document — App_Web Blending

| Field | Value |
|---|---|
| Project | App_Web Blending |
| Company | the Company |
| Document owner | Blending Supervisor |
| Version | 2.14 — Draft for review |
| Date | 2026-12-02 |
| Status | Requirements baseline (pre-design) |
| Diagrams | `docs/diagrams/*.mmd` (Mermaid, versioned separately) |

### Revision history

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-11-09 | Blending Supervisor / Claude | Initial requirements baseline |
| 1.1 | 2026-11-10 | Blending Supervisor / Claude | Guided measurement capture with reading labels (FR-MEAS-01/02); manual entry when a photo is illegible (FR-MEAS-05); assisted photo reading moved to Phase 3 (FR-MEAS-06); pre-filled Master Distiller tasting form (FR-MD-01/02); attachments after closing (FR-BATCH-09); diagrams 02, 07, 08, 09a, 09b updated and 11 added |
| 1.2 | 2026-11-10 | Blending Supervisor / Claude | Blocking ABV tolerance of ±0.3 % v/v (C-9, FR-MEAS-07); one product master file for alcohol type and filtration type (FR-FORM-05, Q-5) |
| 1.3 | 2026-11-10 | Blending Supervisor / Claude | FR-MEAS-07 confirmed: fixed ±0.3 tolerance as a general rule; new reading by new photo or manual correction; rejected readings are not stored |
| 1.4 | 2026-11-10 | Blending Supervisor / Claude | Review findings 1–3: target proof always prevails (C-3 rewritten, examples recalculated); calculated vs measured proof separated; W defined as formula base, INV WG as official volume; rejected ABV readings stored but not printed; corrective additions invalidate the accepted ABV |
| 1.5 | 2026-11-11 | Blending Supervisor / Claude | Answers A6–E3: alcohol split by usage share validated with Product B (C-3); water by formula factor or balance (C-10); barrel whiskey dilution (C-11); non-alcoholic uplift and lb/GL conversion; additions as events with allowed correction ingredients (FR-BATCH-03); PIN, 1 h inactivity lock and signature acts per revision (FR-AUTH-01, FR-DOC-01, FR-DOC-06); examples recalculated with the updated Product A formula |
| 1.6 | 2026-11-11 | Blending Supervisor / Claude | Q-6: Product A keeps its fixed-volume alcohol method (only product); Q-7: non-alcoholic uplift removed (formulation error); Q-8: Log_Batch Total PG uses the target proof; examples recalculated |
| 1.7 | 2026-11-11 | Blending Supervisor / Claude | Q-7 revised: the Product B formula is used as it is, including its 0.05694 uplift on the non-alcoholic lines (origin unknown); uplift restored as a formula parameter and Product B example restored |
| 1.8 | 2026-11-11 | Blending Supervisor / Claude | Answers F–H: audit log moved to Phase 2 (FR-AUD-01); separate documentation and release statuses with OK to pack approved by the Blending Supervisor and endorsed by the Bottling Manager (FR-REL); EWS kept for mail; dedicated Entra app pending IT authorization; ADMIN role; diagrams 12 and 13 added |
| 1.9 | 2026-11-11 | Blending Supervisor / Claude | Q-10–Q-13 and I–J answered: OK to pack requires the Master Distiller's approval; Bottling Manager and Formula Administrators named; read-only folder for viewers; cross backup between server and OneDrive; iPhone and Android; tasting form rules; non-ABV specs only warn; cancel from READY_TO_CLOSE; plant time zone America/Chicago |
| 1.10 | 2026-11-11 | Blending Supervisor / Claude | Answers K–L: the importer finds the formula sheet by its content (sheet names are not standard); the most recent file prevails when a product has two; basic search and controlled reopen moved to Phase 2; hosting on a self-hosted server approved; zero paper excludes the tasting form; parallel run and Quality validation outside the phase estimates; new backlog items (digital tasting form, production procedures with quality traceability) |
| 1.11 | 2026-11-16 | Blending Supervisor / Claude | Product master file received (`Lista_Productos_BOMs.xlsx`, 188 active products): process (CASK / REGULAR / FORMULA) and filtration system per product (FR-FORM-05); proposed mapping to loss categories (Q-15); formula cleanup in progress (~420 files to ~180 on one standard template) |
| 2.0 | 2026-11-17 | Blending Supervisor / Claude | Standard formula template (13 sample files reviewed): fixed-position import, materials catalog, LB solids converted to gallons in the water balance, Product B uplift removed by the cleanup; final loss categories (PADs 2.5 %, Cartridge 1.5 %, Bag 2 %); alcohol type from the formula; 98/2 water split in the preview only; baseline of 15 min is active work. Technical changes from the review: reliable closing with outbox and worker, per-revision snapshot of rules and templates, file id and SHA-256 per file, CSRF and rate limits, test plan. Diagrams 03, 05, 07, 09a, 09b, 09c and 10 updated |
| 2.1 | 2026-11-17 | Blending Supervisor / Claude | Q-16 answered: Product A stays as a legacy file; CASK target proof is the proof of the barrel dump, entered per batch; Internal Spirit for every product, product name in the Log_Batch notes. Review of the 188 files of `the shared BOM_v2/In_Operation folder` (findings report `Documentos/Hallazgos_BOM_v2_In_Operation.xlsx`); import checks added (FR-FORM-01 AC8) |
| 2.2 | 2026-11-17 | Blending Supervisor / Claude | Second and third review of `the shared BOM_v2/In_Operation folder` after the Supervisor's corrections: no pending formula corrections (`Documentos/Hallazgos_BOM_v2_In_Operation_rev3.xlsx`). The import no longer assumes 7 non-alcoholic lines: it finds the water row (`WATER-RO`) and reads every line above it, because Product B Variant has 8 (FR-FORM-01 AC9). Diagram 09a updated |
| 2.3 | 2026-11-17 | Blending Supervisor / Claude | Technical review (6 high-priority findings): a reopen suspends the release and decisions are linked to a revision (FR-BATCH-08, FR-REL-05); complete immutable snapshot with canonical JSON hash (FR-DOC-06); email is at-least-once with key check in n8n (FR-DOC-07); OK to pack needs documents COMPLETE (FR-REL-01); four named PG values and Quality acceptance of the Log_Batch PG (FR-DOC-03, Q-17); input checks and precision (C-12, C-13), CASK without fixed Target Proof at import. Diagrams 08, 09b, 12 and 13 updated |
| 2.4 | 2026-11-17 | Blending Supervisor / Claude | Q-17 answered: Quality and the inventory system owner accept Total PG by target proof and Final Proof measured. Q-18 answered: the proposed rule for repeating the tasting after a reopen is confirmed (FR-REL-05 AC3) |
| 2.5 | 2026-11-17 | Blending Supervisor / Claude | Second technical review: share check only for TARGET_SHARE, own checks for FIXED_VOLUME so Product A stays valid (C-12); a change to the product before closing makes the tasting decision stale (FR-REL-02 AC3–AC4); active formula chosen by declared revision with FORMULA_ADMIN confirmation (FR-FORM-01); catalog factor differences (FR-FORM-09 AC4); CHILL count 20 (total 188); attachment names with seconds and a short UUID; tasting form never overwritten (diagram 11); note mandatory on a rejection; versioned file backup (NFR-07); audit log moved to Phase 0; PG theoretical = Σ PG_i; inputs stored without rounding (C-13). Diagrams 09b, 09c and 11 updated |
| 2.6 | 2026-11-18 | Blending Supervisor / Claude | Final technical adjustments: attachments are created without overwrite and get a new identifier on a name conflict (FR-BATCH-09 AC1); water residue down to −0.000001 gal becomes exactly 0 and lower values are rejected (C-12); one normalized form for decimals in the snapshot, so equivalent values give the same hash (FR-DOC-06 AC5) |
| 2.7 | 2026-11-18 | Blending Supervisor / Claude | Acceptance criteria added to the 12 requirements that had none (FR-FORM-08, FR-BATCH-07, FR-MEAS-04, FR-DOC-02, FR-DOC-04, FR-STOR-03, FR-NOTI-02, FR-MOB-02, FR-REP-02 to FR-REP-05); FR-STOR-03 assigned to Phase 2; new open questions Q-19 and Q-20 about the Batching Record table |
| 2.8 | 2026-11-18 | Blending Supervisor / Claude | Q-19 answered: the temperature column is removed from the Batching Record. Q-20 answered: the Batching Record shows one row per ingredient (FR-DOC-02) |
| 2.9 | 2026-11-18 | Blending Supervisor / Claude | Q-3 answered: records are kept indefinitely until further notice (FR-STOR-03). No open questions remain |
| 2.10 | 2026-11-20 | Blending Supervisor / Claude | Architecture §8.1: modular monolith with a hexagonal approach (ports and adapters) and SOLID principles recorded as agreed design foundations. No functional requirement changed |
| 2.11 | 2026-11-20 | Blending Supervisor / Claude | FR-STOR-02: SharePoint is not available yet, so OneDrive is the storage for now; AC1 (selection by configuration) stays in Phase 0 and the migration script moves to AC2, scheduled with the SharePoint migration (Phase 4 backlog), no longer a Phase 0 exit criterion. Frontend decided: React + Vite (§8.1). Diagram 04: PIN lock applies to the four roles of FR-AUTH-01 AC6 |
| 2.12 | 2026-11-23 | Blending Supervisor / Claude | NFR-07 scope by phase: the Phase 0 exit criterion covers the database part (nightly dump with 30 copies, encrypted copy in OneDrive, weekly integrity check, tested restore); the file snapshots (restic) and the full restore of DB + files are exit criteria of Phase 2, when batch files exist |
| 2.13 | 2026-11-23 | Blending Supervisor / Claude | Application name set to **App_Web Blending** (replaces the working name "Blending Batch App" in the title, project field, introduction, PDF footer text of FR-DOC and diagram headers) |
| 2.14 | 2026-12-02 | Blending Supervisor / Claude | Deployment view (§8.2): database version updated from PostgreSQL 16 to PostgreSQL 18, as approved in the F0-03 technical plan. No requirement changes |

---

## 1. Purpose and scope

This document defines **what** the App_Web Blending must do, **why**, **how success is measured** and **in which order it is delivered**. It is the reference for design, development, testing and acceptance. Technical choices included here are recommendations and are confirmed during the design phase.

### 1.1 Background

The Blending area produces whiskey (barrel dump to totes, with or without water, with or without flavors) and vodka-based products (with coffee, sugars or flavors). Today, for every batch the Blending Supervisor:

1. Looks up the formula in an Excel folder (~420 files today; the Supervisor is consolidating them to ~180 on one standard template).
2. Receives the volume to produce from Planning. One batch covers all bottle formats of the product (6×750 ml, 12×1000 ml, 48×100 ml, 120×50 ml, etc.).
3. Calculates quantities by hand in Excel, adjusting alcohol volume to the actual proof received.
4. Fills three Excel sheets: **Batching Record** (OP-013, rev. Feb-24), **Log_Batch** (OP-004, format approved by Quality) and **Specs**.
5. Enters the batch in the **inventory system** (tax system of record) and copies the INV batch number, wine gallons and tank into the Log_Batch.
6. Measures with a benchtop **density meter** / **alcohol analyzer** (screen only, no connectivity), refractometer (Brix) and pH meter, and photographs the screens.
7. Prints, signs, attaches photos and delivers paper copies to Production and Quality.

**Baseline (current state):** about **15 min** of documentation per batch, **7–10 batches per week**, and about **10 min** per traceability lookup. The recurring problems are lost documents, reprints caused by typos, photos not attached and no control of the internal batch consecutive.

```mermaid
%% App_Web Blending - Current (AS-IS) manual process
%% Version: 1.0 | Date: 2026-11-09 | Owner: Blending Supervisor
flowchart TD
    A([Planning informs cases to produce]) --> B[Search formula in Excel folder]
    B --> C[Calculate quantities by hand<br/>in Excel per batch]
    C --> D[Execute blending in tank<br/>alcohols, water, sugars, flavors]
    D --> E[Fill Batching Record OP-013]
    E --> F[Enter batch in the inventory system]
    F --> G[Copy INV batch #, WG and tank<br/>into Log_Batch OP-004]
    G --> H[Measure in density meter<br/>/ alcohol analyzer, Brix, pH]
    H --> I[Take photos with phone]
    I --> J[Type ABV, Density, SG into Specs]
    J --> K[Print documents and attach photos]
    K --> L[Sign on paper]
    L --> M[Print 2 copies]
    M --> N1[Copy to Production]
    M --> N2[Copy to Quality]
    N1 --> O([Paper archive])
    N2 --> O

    E -. "Pain: typos force reprints" .-> P1{{Rework}}
    I -. "Pain: photos not attached" .-> P2{{Missing evidence}}
    O -. "Pain: lost documents,<br/>~10 min per traceability search" .-> P3{{Slow lookup}}
    B -. "Pain: no internal batch<br/>consecutive control" .-> P4{{Numbering errors}}
```

```mermaid
%% App_Web Blending - Current (AS-IS) manual process
%% Version: 1.0 | Date: 2026-11-09 | Owner: Blending Supervisor
flowchart TD
    A([Planning informs cases to produce]) --> B[Search formula in Excel folder]
    B --> C[Calculate quantities by hand<br/>in Excel per batch]
    C --> D[Execute blending in tank<br/>alcohols, water, sugars, flavors]
    D --> E[Fill Batching Record OP-013]
    E --> F[Enter batch in the inventory system]
    F --> G[Copy INV batch #, WG and tank<br/>into Log_Batch OP-004]
    G --> H[Measure in density meter<br/>/ alcohol analyzer, Brix, pH]
    H --> I[Take photos with phone]
    I --> J[Type ABV, Density, SG into Specs]
    J --> K[Print documents and attach photos]
    K --> L[Sign on paper]
    L --> M[Print 2 copies]
    M --> N1[Copy to Production]
    M --> N2[Copy to Quality]
    N1 --> O([Paper archive])
    N2 --> O

    E -. "Pain: typos force reprints" .-> P1{{Rework}}
    I -. "Pain: photos not attached" .-> P2{{Missing evidence}}
    O -. "Pain: lost documents,<br/>~10 min per traceability search" .-> P3{{Slow lookup}}
    B -. "Pain: no internal batch<br/>consecutive control" .-> P4{{Numbering errors}}
```

*Source: `docs/diagrams/01_process_as_is.mmd`*

### 1.2 Glossary

| Term | Definition |
|---|---|
| WG — Wine Gallon | US gallon of liquid volume (3.7854 L) regardless of alcohol content. |
| PG — Proof Gallon | WG × proof / 100. The unit used for tax purposes. |
| Proof | 2 × ABV (% v/v) at 60 °F. |
| Batch | A single blend made in one tank for all bottle formats of a product. |
| Internal batch number | App consecutive per product: `{PRODUCT-CODE}-0001`. |
| INV batch number | Number generated by the inventory system for the same batch. |
| Formula version | Immutable snapshot of a formula. Each batch is linked to the version it used. |
| Loss category | Expected process loss of a product, set by its filtration: Transfer (no filtration) 1 %, Chill Filtration 3 %, Chill Filtration + Cartridge 4 %, PADs 2.5 %, Cartridge 1.5 %, Bag 2 % (1 % bag + 1 % standard transfer). Exactly one per product. |
| Preview | Informational calculation of a formula that is not saved and does not consume a batch number. |
| W — Formula base volume | Calculation base of the formula in WG. It is **not** the final volume in the tank. |
| Official batch volume | The WG reported by the inventory system for the batch. It is the reference for documents and reports. |
| Target proof | Proof defined by the formula. It always prevails in the calculation. |
| Measured final proof | Proof of the approved final DMA reading (2 × approved ABV). |

---

## 2. Objectives

### 2.1 Main objective

**Digitalize the end-to-end documentation of every blending batch so that it is created, calculated, signed, stored and communicated without paper. The goal is to cut documentation time per batch by 70 % (from ~15 min to ≤ 4.5 min) and eliminate lost or incomplete batch records, within 4 weeks of Phase 2 go-live.**

### 2.2 Sub-objectives

| ID | Sub-objective | Measured by (see §12) |
|---|---|---|
| SO-1 | Calculate every batch automatically from the formula and the actual proofs, with zero manual arithmetic. | M-3 |
| SO-2 | Generate the Batching Record, Log_Batch and Specs as PDFs automatically. The Log_Batch must keep the structure approved by Quality. | M-4 |
| SO-3 | Store each batch in its own folder `Productos/<Product>/<BATCH>/`, including photos, with a continuous consecutive per product. | M-5, M-6 |
| SO-4 | Notify Production and Quality by email when a batch is closed, with a summary and a link. | M-7 |
| SO-5 | Allow capture and consultation from a smartphone, inside and outside the plant. | M-8 |
| SO-6 | Provide reports (batches per period/product, associated losses, material consumption) and fast traceability. | M-9 |
| SO-7 | Leave an architecture ready for future integrations (SharePoint, OCR of instrument photos, warehouse, the inventory system import). | §8 architecture review |

### 2.3 Non-objectives (out of scope for this project)

- Replacing or writing data into the **inventory system** (it remains the tax system of record).
- Inventory management and purchasing.
- Production planning (it remains with Planning).
- Automatic control of equipment (pumps, tanks).
- The filtration section of the Batching Record (cartridge, plates, carbon, pads, sensory, temperatures). It is not used and is removed from the generated document.
- Log_Batch fields that are not filled today: DSP Name/Number, TTB Approved Formula, pH, Color, Acid Level, Internal Lot Notes, Spirit Lot, Account and the Material Name / Lot / Qty table. They remain **blank** in the PDF to preserve the approved structure.
- Digital approval by the Master Distiller. The tasting form stays physical: the app generates it pre-filled and ready to print (FR-MD-01), the signed form is attached as a photo or scan (FR-MD-02), and the Blending Supervisor records the Master Distiller's decision in the app (FR-REL-02).
- Raw-material lot traceability and barrel-level registry in Phases 0–3 (see §11, Phase 4 backlog).
- Temperature correction of volumes (TTB gauging tables). The density meter reports values corrected to 60 °F; any other correction is done manually by the Supervisor outside the app.

---

## 3. Stakeholders, users and roles

| Role | People | Permissions |
|---|---|---|
| Blending Supervisor (`SUPERVISOR`, `ADMIN`) | 1 | Create, edit, cancel, sign and close batches; record the Master Distiller decision; approve OK to pack; formula preview; consult and print everything; manage distribution lists; manage users and roles (ADMIN); consult the audit log. Records all additions (no other operators). |
| Formula Administrator (`FORMULA_ADMIN`) | 2: Formula Admin 1 (formula.admin.1@example.com) and Formula Admin 2 (formula.admin.2@example.com) | Create formulas, create new formula versions, import Excel formulas, maintain specs and loss categories. The Blending Supervisor does not modify formulas. |
| Production (`VIEWER`) | 2 supervisors | Consult batches, download/print PDFs, open the folder, run reports, formula preview. |
| Quality (`VIEWER`) | 4 people | Same as Production. |
| Bottling Manager (`RELEASE_APPROVER`) | 1: Release Approver (release.approver@example.com) | Gives the endorsement (visto bueno) that completes OK to pack (FR-REL-03). Consults batches. |
| Master Distiller | 1 (not a user) | Evaluates the finished product on the printed *Quality Control Tasting Analysis* form that the app generates pre-filled. The Blending Supervisor attaches the signed form and records the decision (FR-REL-02). |
| Management | — | Any future change to the retention rule (FR-STOR-03) and approval for the hosting arrangement. |

**Initial distribution lists** (configurable in the app):
- Production: production.1@example.com, production.2@example.com
- Quality: quality.1@example.com, quality.2@example.com, quality.3@example.com, quality.4@example.com
- OK to pack request (FR-REL-03): release.approver@example.com

---

## 4. Process to be (target)

```mermaid
%% App_Web Blending - Target (TO-BE) digital process
%% Version: 1.8 | Date: 2026-11-11 | Owner: Blending Supervisor
flowchart TD
    A([Planning informs volume to produce]) --> B[Select product in app<br/>formula loaded automatically]
    B --> C{Sizing mode}
    C -->|Target WG| D[Enter wine gallons to produce]
    C -->|Base ingredient| D2[Enter base ingredient qty<br/>e.g. coffee received]
    D --> E[Enter actual proof of each alcohol]
    D2 --> E
    E --> F[App calculates every ingredient<br/>PG from target proof, WG adjusted by actual proof]
    F --> G[Create batch: app assigns<br/>PRODUCT-0001 consecutive]
    G --> H[Record additions from phone<br/>draft can span several days]
    H --> I[Enter the inventory system data<br/>INV batch #, WG, tank]
    I --> J[Guided capture: each step says<br/>DENSITY & SG or ABV & PROOF<br/>photo + values]
    J --> J2{Photo legible?}
    J2 -->|No| J3[Mark illegible, type values<br/>photo is still saved]
    J2 -->|Yes| K0[Values verified]
    J3 --> K0
    K0 --> AB{ABV within target ± 0.3?}
    AB -->|No - alert, reading stored as REJECTED| AJ[Correct the batch<br/>record addition if any]
    AJ --> AN[New ABV reading:<br/>new photo or manual correction]
    AN --> AB
    AJ -. "addition after approval<br/>invalidates approved ABV" .-> AN
    AB -->|Yes| T[Generate pre-filled tasting form<br/>for Master Distiller and print]
    T --> K{Mandatory data complete?}
    K -->|No| H
    K -->|Yes| L[Optional: attach signed<br/>tasting form]
    L --> M[Supervisor signs electronically]
    M --> N[App generates PDFs:<br/>Batching Record, Log_Batch, Specs, Complete]
    N --> O[Files saved in<br/>Productos/Product/BATCH/]
    O --> P[Email summary + link to<br/>Production and Quality]
    P --> RL[Release: Supervisor records<br/>Master Distiller decision]
    RL -->|Rejected| RJ[Release REJECTED<br/>email Production + Quality]
    RL -->|Approved| OK1[Supervisor approves OK to pack<br/>PIN]
    OK1 --> OK2[Bottling Manager endorsement<br/>PIN]
    OK2 --> RA[Release APPROVED<br/>email Production + Quality]
    RA --> Q([Consult and reports from<br/>any device])
    RJ --> Q
    P --> R[Optional: attach files after closing<br/>e.g. signed tasting form<br/>no PDF regeneration]
    R --> O
```

```mermaid
%% App_Web Blending - Target (TO-BE) digital process
%% Version: 1.8 | Date: 2026-11-11 | Owner: Blending Supervisor
flowchart TD
    A([Planning informs volume to produce]) --> B[Select product in app<br/>formula loaded automatically]
    B --> C{Sizing mode}
    C -->|Target WG| D[Enter wine gallons to produce]
    C -->|Base ingredient| D2[Enter base ingredient qty<br/>e.g. coffee received]
    D --> E[Enter actual proof of each alcohol]
    D2 --> E
    E --> F[App calculates every ingredient<br/>PG from target proof, WG adjusted by actual proof]
    F --> G[Create batch: app assigns<br/>PRODUCT-0001 consecutive]
    G --> H[Record additions from phone<br/>draft can span several days]
    H --> I[Enter the inventory system data<br/>INV batch #, WG, tank]
    I --> J[Guided capture: each step says<br/>DENSITY & SG or ABV & PROOF<br/>photo + values]
    J --> J2{Photo legible?}
    J2 -->|No| J3[Mark illegible, type values<br/>photo is still saved]
    J2 -->|Yes| K0[Values verified]
    J3 --> K0
    K0 --> AB{ABV within target ± 0.3?}
    AB -->|No - alert, reading stored as REJECTED| AJ[Correct the batch<br/>record addition if any]
    AJ --> AN[New ABV reading:<br/>new photo or manual correction]
    AN --> AB
    AJ -. "addition after approval<br/>invalidates approved ABV" .-> AN
    AB -->|Yes| T[Generate pre-filled tasting form<br/>for Master Distiller and print]
    T --> K{Mandatory data complete?}
    K -->|No| H
    K -->|Yes| L[Optional: attach signed<br/>tasting form]
    L --> M[Supervisor signs electronically]
    M --> N[App generates PDFs:<br/>Batching Record, Log_Batch, Specs, Complete]
    N --> O[Files saved in<br/>Productos/Product/BATCH/]
    O --> P[Email summary + link to<br/>Production and Quality]
    P --> RL[Release: Supervisor records<br/>Master Distiller decision]
    RL -->|Rejected| RJ[Release REJECTED<br/>email Production + Quality]
    RL -->|Approved| OK1[Supervisor approves OK to pack<br/>PIN]
    OK1 --> OK2[Bottling Manager endorsement<br/>PIN]
    OK2 --> RA[Release APPROVED<br/>email Production + Quality]
    RA --> Q([Consult and reports from<br/>any device])
    RJ --> Q
    P --> R[Optional: attach files after closing<br/>e.g. signed tasting form<br/>no PDF regeneration]
    R --> O
```

*Source: `docs/diagrams/02_process_to_be.mmd`*

### 4.1 Batch lifecycle

```mermaid
%% App_Web Blending - Batch lifecycle (state diagram)
%% Version: 2.3 | Date: 2026-11-11 | Owner: Blending Supervisor
stateDiagram-v2
    [*] --> DRAFT: Create batch (number assigned)
    DRAFT --> IN_PROGRESS: First addition recorded
    DRAFT --> CANCELLED: Cancel with reason
    IN_PROGRESS --> IN_PROGRESS: More additions / INV data / measurements
    IN_PROGRESS --> CANCELLED: Cancel with reason
    IN_PROGRESS --> READY_TO_CLOSE: All mandatory items complete
    READY_TO_CLOSE --> IN_PROGRESS: Data edited
    READY_TO_CLOSE --> CANCELLED: Cancel with reason
    READY_TO_CLOSE --> CLOSED: Signed with PIN, snapshot frozen (PDFs and email by the worker)
    CLOSED --> CLOSED: Attach file (append-only, no PDF regeneration)
    CLOSED --> REOPENED: Reopen with mandatory reason (release suspended, FR-REL-05)
    REOPENED --> CLOSED: Re-sign, PDFs regenerated as Rev 1, 2...
    CANCELLED --> [*]
    CLOSED --> [*]
    note right of CANCELLED
        Number is never reused
    end note
    note right of CLOSED
        Data of the revision read-only.
        Documents PENDING, then COMPLETE or FAILED.
        OK to pack only with documents COMPLETE.
        attachments can be added.
        Release tracked separately (diagram 12)
    end note
```

```mermaid
%% App_Web Blending - Batch lifecycle (state diagram)
%% Version: 2.3 | Date: 2026-11-11 | Owner: Blending Supervisor
stateDiagram-v2
    [*] --> DRAFT: Create batch (number assigned)
    DRAFT --> IN_PROGRESS: First addition recorded
    DRAFT --> CANCELLED: Cancel with reason
    IN_PROGRESS --> IN_PROGRESS: More additions / INV data / measurements
    IN_PROGRESS --> CANCELLED: Cancel with reason
    IN_PROGRESS --> READY_TO_CLOSE: All mandatory items complete
    READY_TO_CLOSE --> IN_PROGRESS: Data edited
    READY_TO_CLOSE --> CANCELLED: Cancel with reason
    READY_TO_CLOSE --> CLOSED: Signed with PIN, snapshot frozen (PDFs and email by the worker)
    CLOSED --> CLOSED: Attach file (append-only, no PDF regeneration)
    CLOSED --> REOPENED: Reopen with mandatory reason (release suspended, FR-REL-05)
    REOPENED --> CLOSED: Re-sign, PDFs regenerated as Rev 1, 2...
    CANCELLED --> [*]
    CLOSED --> [*]
    note right of CANCELLED
        Number is never reused
    end note
    note right of CLOSED
        Data of the revision read-only.
        Documents PENDING, then COMPLETE or FAILED.
        OK to pack only with documents COMPLETE.
        attachments can be added.
        Release tracked separately (diagram 12)
    end note
```

*Source: `docs/diagrams/08_state_batch_lifecycle.mmd`*

### 4.2 Release status

```mermaid
%% App_Web Blending - Release status (OK to pack), independent from the documentation status
%% Version: 2.3 | Date: 2026-11-11 | Owner: Blending Supervisor
stateDiagram-v2
    [*] --> PENDING: Batch created
    PENDING --> PENDING: Master Distiller decision Approved recorded
    PENDING --> AWAITING_ENDORSEMENT: Supervisor approves OK to pack (PIN, documentation CLOSED, documents COMPLETE, MD Approved for this revision)
    AWAITING_ENDORSEMENT --> APPROVED: Bottling Manager endorsement (PIN, different user)
    PENDING --> REJECTED: Master Distiller decision Rejected
    AWAITING_ENDORSEMENT --> REJECTED: Master Distiller decision Rejected
    AWAITING_ENDORSEMENT --> SUSPENDED: Batch reopened
    APPROVED --> SUSPENDED: Batch reopened
    SUSPENDED --> PENDING: New revision closed, documents COMPLETE (approvals repeated)
    APPROVED --> [*]
    REJECTED --> [*]
    note right of APPROVED
        Email to Production and Quality
        Decisions stored in BATCH_Release.pdf
    end note
    note right of SUSPENDED
        Previous OK to pack not valid
        Email to Bottling Manager, Production and Quality
    end note
    note right of REJECTED
        Email to Production and Quality with reason
        Documentation stays CLOSED
    end note
```

```mermaid
%% App_Web Blending - Release status (OK to pack), independent from the documentation status
%% Version: 2.3 | Date: 2026-11-11 | Owner: Blending Supervisor
stateDiagram-v2
    [*] --> PENDING: Batch created
    PENDING --> PENDING: Master Distiller decision Approved recorded
    PENDING --> AWAITING_ENDORSEMENT: Supervisor approves OK to pack (PIN, documentation CLOSED, documents COMPLETE, MD Approved for this revision)
    AWAITING_ENDORSEMENT --> APPROVED: Bottling Manager endorsement (PIN, different user)
    PENDING --> REJECTED: Master Distiller decision Rejected
    AWAITING_ENDORSEMENT --> REJECTED: Master Distiller decision Rejected
    AWAITING_ENDORSEMENT --> SUSPENDED: Batch reopened
    APPROVED --> SUSPENDED: Batch reopened
    SUSPENDED --> PENDING: New revision closed, documents COMPLETE (approvals repeated)
    APPROVED --> [*]
    REJECTED --> [*]
    note right of APPROVED
        Email to Production and Quality
        Decisions stored in BATCH_Release.pdf
    end note
    note right of SUSPENDED
        Previous OK to pack not valid
        Email to Bottling Manager, Production and Quality
    end note
    note right of REJECTED
        Email to Production and Quality with reason
        Documentation stays CLOSED
    end note
```

*Source: `docs/diagrams/12_state_release.mmd`*

---

## 5. Calculation rules (normative)

These rules are the basis of requirement FR-CALC and of its acceptance tests. The input checks are in C-12, and precision and rounding in C-13.

**Inputs:** formula version, sizing mode and value, actual proof of each alcohol.

| # | Rule | Formula |
|---|---|---|
| C-1 | **Batch WG — Target mode.** The user enters the wine gallons to produce. The app never asks for cases. | `W = entered WG` |
| C-2 | **Batch WG — Base-ingredient mode.** The user enters the quantity of one formula ingredient (e.g. coffee received). For barrel whiskey the base is the dumped whiskey (C-11). | `W = base qty / factor_base` |
| C-3 | **Proof gallons are fixed by the target proof** (method TARGET_SHARE, default). The "% Uso" of each alcohol is its share of the target PG (in the formulas the shares add up to 1; a formula whose shares differ from 1 by more than 0.0001 is rejected, C-12, so dividing by Σ usage only absorbs rounding). Validated with Product B (GNS 0.9215 + corn whiskey 0.0785). **Only exception: Product A** (method FIXED_VOLUME). Its formula is used as written: "% Uso" is the volume fraction at the formula proof, which gives a higher theoretical proof (50.96) on purpose to compensate for the volume of the sugars. | TARGET_SHARE: `PG_target = W × target_proof / 100`; `PG_i = PG_target × usage_i / Σ usage_j`. FIXED_VOLUME: `PG_i = W × usage_i × formula_proof_i / 100` |
| C-4 | **Wine gallons of each alcohol are adjusted by the actual proof.** | `WG_i = PG_i / (actual_proof_i / 100)` |
| C-5 | **Non-alcoholic ingredients.** Each line has a "% Use" per WG of W and a unit (GAL or LB). LB items (solids such as sugar, dextrose or carbon) are converted to gallons with the "Gal per UOM" factor of the solids catalog (granulated sugar 0.0755 gal/lb; carbon powder 0, so it takes no volume). There is no uplift: the standard template removed the 0.05694 factor of Product B. Water: see C-10. | `Qty_k = use_k × W` (in its unit); `Gal_k = Qty_k` (GAL) or `Qty_k × gal_per_UOM_k` (LB) |
| C-6 | **Batch totals.** The *calculated proof* equals the target proof by construction (with FIXED_VOLUME it is the theoretical proof of the formula, e.g. 50.96 for Product A). The ABV check (C-9) always uses the target proof. The *measured final proof* comes only from the approved DMA reading (FR-MEAS-07). No field labelled "final" uses the calculated value. | `Total PG = Σ PG_i`; `Calculated proof = Total PG / W × 100`; `Measured final proof = 2 × approved ABV` |
| C-7 | **Expected loss.** One category per product, mutually exclusive. It is informational and does not change the quantities. It is calculated on the official INV volume; before INV data exists, W is used as an estimate. | `Loss WG = WS_WG × loss_pct`; `Expected net WG = WS_WG − Loss WG` |
| C-8 | **Proof not confirmed (preview only).** In the preview (FR-FORM-07), an alcohol without an actual proof uses the formula proof and the result is flagged "proof not confirmed". A batch cannot be created until every alcohol has an actual proof (FR-CALC-02). | — |
| C-9 | **ABV tolerance (blocking).** The measured ABV of the finished batch must be within ±0.3 % v/v of the target ABV. This is ±0.6 proof. | `Target ABV = target proof / 2`; `accepted if \|ABV − Target ABV\| ≤ 0.3` |
| C-10 | **Water.** CASK products take no water. REGULAR and FORMULA products take the balance up to W, so the balance absorbs the difference of the actual proofs. A legacy formula may still use a fixed factor. **In the preview only**, the water is split into 98 % to add first and 2 % reserved for the proof adjustment (Procedimiento sheet); the batch shows the full water. | Balance: `Water = W − Σ WG_i − Σ Gal_k`; Fixed: `Water = factor_w × W`; Preview: `Initial = 0.98 × Water`, `Reserve = 0.02 × Water` |
| C-11 | **Barrel whiskey.** The base is the dumped whiskey (WG and initial proof from the inventory system dump). REGULAR barrel products are diluted to the target proof. **CASK products take no water and have no fixed target:** barrels never reach the same proof, so the target proof of the batch is the proof of the dump, entered when the batch is created; the ABV check (C-9) uses it. | REGULAR: `W = WG_barrel × initial_proof / target_proof`; `Water = W − WG_barrel`. CASK: `W = WG_barrel`; `target_proof = dump_proof`; `Water = 0` |
| C-12 | **Input checks (blocking).** The engine rejects the calculation, with a message naming the field, when: an actual or formula proof is outside `0 < proof ≤ 200`; the target proof is outside `0 < target ≤ 200`; W ≤ 0; in base-ingredient mode the base quantity ≤ 0 or the base factor (its % use) = 0; a % use is negative; the water of a REGULAR or FORMULA batch is below −0.000001 gal (actual proofs too low for the target, or solids taking too much volume); a CASK batch has no dump proof; with TARGET_SHARE, the alcohol shares differ from 1 by more than 0.0001 (shares are never normalized silently); with FIXED_VOLUME (Product A), the shares are volume fractions and do not have to add up to 1, so the check is instead that each fraction is in `0 < usage_i ≤ 1`, that the fractions of alcohols and non-alcoholic GAL lines add up to at most 1, and that the theoretical proof of the formula (C-6) is in `0 < proof ≤ 200`. A water result from −0.000001 gal up to 0 is numerical residue: it is not rejected and the water is set to exactly 0, so a negative water value is never stored or shown. | `0 < proof ≤ 200`; `W > 0`; `factor_base > 0`; `Water < −0.000001` is rejected; `−0.000001 ≤ Water < 0` becomes `Water = 0`; TARGET_SHARE: `\|Σ usage − 1\| ≤ 0.0001`; FIXED_VOLUME: `0 < usage_i ≤ 1`, `Σ usage_i + Σ use_k(GAL) ≤ 1` |
| C-13 | **Precision and rounding.** The engine uses decimal arithmetic (Python `Decimal`, 28 significant digits), never binary floating point. **Inputs are stored without rounding:** formula factors (% use, proofs, gal per UOM) are taken from the Excel cell with their shortest exact decimal form (`Decimal(repr(x))`, e.g. 0.949624777146647) and stored in PostgreSQL `NUMERIC` with no fixed scale; typed values (proofs, WG, readings) are stored exactly as entered. Derived values are rounded to 10 decimals with ROUND_HALF_UP and stored for reports, but every calculation and every decision (C-9, C-12) is recomputed from the stored inputs and the engine version, never from stored derived values. Values are rounded only for display and for the PDFs, with ROUND_HALF_UP: WG, PG, gal and lb to 2 decimals; proof to 1 decimal; ABV to 2 decimals; density and SG to 4 decimals. The tolerance check (C-9) compares the measured ABV as entered with the target ABV (`target proof / 2`, exact); the limit 0.3 is inclusive. Every batch revision stores the engine version, and its snapshot keeps the inputs, the derived values and the C-9 result. | `display = round_half_up(value, n)`; inputs: `NUMERIC` exact; derived: 10 decimals |

**Reference test cases** (validated by the Blending Supervisor before they become acceptance tests):

| Input | Expected output |
|---|---|
| Product A (FIXED_VOLUME, formula updated 2026-11-10), target mode W = 2,000 WG, GNS actual proof 191.3 | GNS PG = 1,019.25; GNS WG = 532.80; calculated proof 50.96; Cold Brew 1,108.00 GL; Dextrose 3,820.60 lb; Dark Brown 330.60 lb; Light Brown 770.16 lb |
| Product A, base mode: Coffee 1,000 GL (factor 0.554) | W = 1,805.05 WG; GNS PG = 919.90; GNS WG @191.3 = 480.87 (matches the Excel); GNS WG @191.5 = 480.36 |
| Product B (`BOM-PRODUCTB750x12-70P.xlsx`, standard template 2026-11-16), W = 3,090.82 WG, target proof 70, GNS @191.5, corn whiskey @120 | GNS 1,041.11 WG; Corn whiskey 141.53 WG; Peanut Butter 10.71 GL; Heat 1.98 GL; Jalapeño 1.24 GL; Sugar 349.66 GL; Caramel 1.29 GL; Water (balance) 1,543.30 GL |
| Product C (`PRODUCTC86P-750X6`, two alcohols), W = 1,000 WG, target 86, bourbon 0.3 @117.2, Canadian whisky 0.7 @114.84 | Bourbon 220.14 WG; Canadian whisky 524.21 WG; Water 255.66 GL |
| Product D (`PRODUCTD-50ML-US-TRAY`, LB solids), W = 1,000 WG, target 80, bourbon @116 | Bourbon 689.66 WG; Banana flavor 5.68 GL; Carbon powder 1.58 lb (0 gal); Granulated sugar 946.35 lb = 71.45 gal; Water 233.22 GL |
| Product E (`PRODUCTE-750x6RYE`, CASK), W = 1,000 WG, target 115, rye @115 | Rye 1,000.00 WG; Water 0 |
| 666 Vodka preview (`666VODKA-750x6-80P`), W = 1,000 WG, target 80, GNS @191.2 | GNS 418.41 WG; Water 581.59 GL → add 569.96 GL first, 11.63 GL reserved |
| Barrel whiskey: 500 WG at 120 proof, target proof 90 | W = 666.67 WG; Water = 166.67 GL |
| Product with Chill Filtration (3 %), W = 2,000 | Loss = 60.00 WG; expected net = 1,940.00 WG |
| ABV check, target proof 50 (target ABV 25.0) | Accepted range 24.70 – 25.30. Measured 24.80 → OK. Measured 24.65 or 25.35 → blocked |

---

## 6. Functional requirements

Priority uses MoSCoW (**M**ust, **S**hould, **C**ould). The phase number refers to §11. Each requirement has acceptance criteria (AC) that can be tested.

### 6.1 Authentication and access (AUTH)

**FR-AUTH-01 — Passwordless login with company email (M, Phase 0).** Users sign in with a single-use link sent to their company email.
- AC1: Only emails registered and active in the app receive a link. The response message is identical for unknown emails, so the app does not reveal which accounts exist.
- AC2: The link expires after 15 minutes and works only once. A second use shows "link expired" and offers a new link.
- AC3: Opening the link from Outlook preview or a security scanner does not sign the user in. A "Sign in" button press (POST) is required.
- AC4: At most 5 link requests per email per hour. Further requests are rejected and logged.
- AC5: The session lasts up to 12 h, or up to 30 days on a device marked "trusted". After that, a new sign-in link is required. Logout invalidates the session.
- AC6: For ADMIN, SUPERVISOR, FORMULA_ADMIN and RELEASE_APPROVER, after **1 hour of inactivity** the app locks and asks for the personal PIN (4–6 digits) instead of a new link. VIEWER sessions do not use a PIN.
- AC7: The PIN is stored hashed. After 5 wrong attempts the session is closed and a new sign-in link is required. The PIN is reset only through a sign-in link.

**FR-AUTH-02 — Role-based permissions (M, Phase 0).** Roles ADMIN, SUPERVISOR, FORMULA_ADMIN, RELEASE_APPROVER and VIEWER as in §3. A user can have several roles.
- AC1: A VIEWER cannot create, edit, sign or close a batch. The UI hides those actions and the API returns 403.
- AC2: Only FORMULA_ADMIN can create or modify formulas, specs and loss categories.

**FR-AUTH-03 — User administration (M, Phase 0).** Only ADMIN users add or deactivate users and assign roles. Initially the only ADMIN is the Blending Supervisor; more ADMIN users can be added later.
- AC1: A deactivated user cannot request a link, and their open sessions are revoked within 1 minute.
- AC2: Every change of users and roles is recorded in the audit log (FR-AUD-01).

### 6.2 Formula catalog (FORM)

**FR-FORM-01 — Bulk import of Excel formulas (M, Phase 1).** Import the active formula files (~180 after the Supervisor's cleanup). They use one **standard template** with fixed positions, so the importer reads cells directly:

| Sheet | Cells | Content |
|---|---|---|
| Formula | B4, B5, B6, E5, E6, E7, B8 | Internal Spirit, Item ID, Product, Rev. date, Customer, Rev. No., Target Proof |
| Formula | rows 11–13 (A, B, C) | Up to 3 alcohols: code, proof, % use |
| Formula | from row 17 down to the row before water (A, B, C, D, G) | Non-alcoholic lines: description, item, UOM, % use, gal per UOM. The standard template has 7 rows; a file may have more (Product B Variant has 8, rows 17–24) |
| Formula | row whose item is `WATER-RO` (row 24 in the standard template) | Water (balance) |
| Formula | the rows below the label "CHECKS (all must be OK)", column C (rows 29–35 in the standard template) | Template checks; all must be "OK" |
| Procedimiento | C5, C6 | Process and filtration |
| Catalogo (hidden) | TablaAlcoholes, TablaSolidos | Materials catalog (FR-FORM-09) |

Sheets such as "Assemblies" (packaging) or a hidden "NO USAR" are ignored. Files that are not on the standard template (for example Product A, Q-16) go through the label-based legacy parser, which locates "Item ID", "Target Proof" and the material lists by their labels and detects FIXED_VOLUME from the cell formulas. If two files exist for the same product, the most recent one is decided by the **revision declared in the file** (Rev. No. in E7, then Rev. date in E5), not by the file's last-modified date, which is only shown as information. The importer proposes that file as the new version and FORMULA_ADMIN confirms the activation in the app; the other file is stored as a previous, read-only version (Q-14).
- AC1: The importer produces a report with one line per file: OK, warning or error, and the reason.
- AC2: 100 % of files are either imported or listed with a specific error. No file is skipped silently.
- AC3: For a sample of 20 formulas chosen by the Supervisor, plus every formula used in the first month, the quantities calculated by the app match the Excel to within ±0.01 units.
- AC4: Imported formulas are stored as version 1, linked to the source file name.
- AC5: When two files belong to the same product, the import report lists both with their Rev. No., Rev. date and last-modified date, and proposes the one with the highest declared revision. Nothing is activated until FORMULA_ADMIN confirms it. Two files with the same Rev. No. and Rev. date are reported as an error.
- AC6: A standard-template file with any check different from "OK" or a missing Item ID is reported as an error and not activated. A missing Target Proof is an error for REGULAR and FORMULA. For CASK the Target Proof of the file is informational: the batch takes the dump proof (C-11).
- AC7: The import stores the SHA-256 of the source file, so a re-import of an unchanged file does not create a new version.
- AC8: The import report applies at least these checks: Item ID present, unique and equal to the product master; file named `BOM-<Item ID>.xlsx`; Internal Spirit and product name present; process and filtration equal to the product master; FORMULA with at least one non-alcoholic line; no alcohol line with 0 % use; every LB code in the solids catalog; the same catalog in every file. The first run on 2026-11-17 is in `Documentos/Hallazgos_BOM_v2_In_Operation.xlsx`.
- AC9: The importer locates the water row by its item `WATER-RO` and the checks by their label, and reads every non-alcoholic line between row 17 and the water row. A file with 8 non-alcoholic lines (Product B Variant: water in row 25, checks in rows 30–36) imports with the same result as the Excel. A file where neither the water row nor the checks label is found is reported as an error.

**FR-FORM-02 — Formula content (M, Phase 1).** A formula version stores the Item ID, product name, customer, internal spirit, Rev. No. and Rev. date, target proof, the alcohol method (TARGET_SHARE by default; FIXED_VOLUME only for Product A) and the water mode (NONE / BALANCE / FIXED). It stores up to 3 alcohol lines (catalog code, formula proof, usage share of the target PG) and every non-alcoholic line of the file, with no fixed limit (item, description, unit GAL/LB, % use per WG, gal per UOM). It also stores the correction diluent of the product: water, or for products without water a formula ingredient (Product A: coffee).
- AC1: A formula cannot be saved without a target proof and at least one alcohol line.
- AC2: Units are restricted to GAL and LB. Every LB line has a gal-per-UOM factor (0 is allowed).

**FR-FORM-03 — Formula versioning (M, Phase 1).** Changing a formula creates a new version. Previous versions remain read-only.
- AC1: Each batch keeps the version it was created with, and reprinting a closed batch shows that version's values.
- AC2: The version history shows the date, the author and the changed lines.
- AC3: Each batch revision keeps a snapshot of the rules it used: formula version, spec version, loss %, ABV tolerance and the versions of the document templates. Reprints and revisions use that snapshot, never the current values.

**FR-FORM-04 — New formulas (M, Phase 1).** FORMULA_ADMIN can create a formula from scratch in the app.
- AC1: A new product starts its consecutive at `-0001` unless a starting number is set (FR-BATCH-02).

**FR-FORM-05 — Product master: process, filtration, loss category and alcohol type (M, Phase 1).** The app imports the product master `Documentos/Lista_Productos_BOMs.xlsx`, sheet "Productos" (one row per product, key Item ID). It uses only the rows with STATUS = ACTIVO (188 on 2026-11-16) and the columns J FILTRADO (S/N), K PROCESO and L sistema de filtrado. The alcohol type printed on the tasting form comes from the formula (cell B4, Internal Spirit); column I of the master is used only when the formula has none.

The process sets how the batch is made:

| PROCESO | Meaning | Products (active) | Water rule |
|---|---|---|---|
| CASK | Cask strength: barrel dump straight to the tote, no water | 81 | NONE |
| REGULAR | Alcohol + water only, barrel dumps or ready liquids allowed | 91 | Dilution (C-10 / C-11) |
| FORMULA | Flavored: sweeteners, flavors, colors | 16 | From the formula (C-10) |

The filtration system sets the loss category (confirmed by the Blending Supervisor):

| FILTRADO / sistema de filtrado | Loss category | Products (active) |
|---|---|---|
| N (no filtration) | Transfer 1 % | 156 |
| CHILL | Chill Filtration 3 % | 20 |
| CARTUCHO / CHILL | Chill Filtration + Cartridge 4 % | 2 |
| PADs | PADs 2.5 % | 5 |
| CARTUCHO | Cartridge 1.5 % | 3 |
| BAG | Bag 2 % (1 % bag + 1 % standard transfer) | 2 |
- AC1: A product without a loss category cannot be used to create a batch. The default suggested is Transfer 1 %.
- AC2: The import report lists every active row with missing or inconsistent data (no Item ID, Item ID repeated, no target proof, file blocked) so it can be fixed in the file. The number of rows is given by each import report; it is not fixed in this document.

**FR-FORM-06 — Specs per product (S, Phase 1).** Store target, low and high values for ABV, SG, Density, pH and Brix where they exist, with a flag for acceptance criterion or informational only.
- AC1: Products without specs work normally and show "No spec".

**FR-FORM-07 — Formula preview (M, Phase 1).** Any user can simulate a formula by choosing a sizing mode and value and optional actual proofs, on mobile or desktop.
- AC1: The result shows every ingredient and the totals, using the rules in §5.
- AC2: Nothing is stored and no batch number is consumed.
- AC3: The screen and any print are watermarked "PRELIMINARY — NOT A BATCH RECORD".
- AC4: The SUPERVISOR can turn a preview into a batch without retyping inputs.
- AC5: The preview shows the water in two parts: 98 % to add first and 2 % reserved for the proof adjustment (C-10). The batch and its documents show the full water.

**FR-FORM-08 — Case-to-WG helper (C, Phase 3).** An optional helper converts cases × format (e.g. 6×750 ml, 48×100 ml) into WG to fill the target. It is never required.
- AC1: The helper uses the formula of the standard template: `WG = cases × bottles per case × bottle size (L) / 3.7854 × (1 + overage %)`. Example: 100 cases of 6×750 ml with 0 % overage give 118.88 WG.
- AC2: The result only fills the target WG field, and the user can change it. A batch can be created without opening the helper.

**FR-FORM-09 — Materials catalog (M, Phase 1).** The app imports the catalog of the standard template: alcohols (inventory code, standard name, type, nominal proof) and solids (item code, description, gal per UOM). FORMULA_ADMIN maintains it in the app.
- AC1: A formula line whose code is not in the catalog is reported in the import.
- AC2: Changing a gal-per-UOM factor creates a new catalog version; closed batches keep the factor they used.
- AC3: The app keeps a single catalog. A file whose hidden catalog differs from it is reported, and the app catalog prevails.
- AC4: When the factor of a file (gal per UOM or nominal proof) differs from the app catalog, the formula is not activated automatically. FORMULA_ADMIN chooses: (a) update the app catalog to the file's value, which creates a new catalog version, and then the equivalence with the Excel (FR-FORM-01 AC3) is checked normally; or (b) keep the app value, and then the equivalence is checked against the Excel recalculated with the app factor, and the difference with the original Excel is shown in the import report with the decision recorded. In the review of 2026-11-17 no factor differed; the differences were an extra solid (Variant) and a description and order (Product D).

### 6.3 Calculation engine (CALC)

**FR-CALC-01 — Calculation per §5 (M, Phase 1).** The engine implements rules C-1 to C-13.
- AC1: The reference test cases in §5 pass exactly at 2 decimals.
- AC2: Automated tests cover single-alcohol, multi-alcohol, base-ingredient mode, formulas with water, LB and GL units, and missing proof.
- AC3: The Blending Supervisor validates the reference test cases before they become acceptance tests.
- AC4: Automated tests cover every rejection of C-12 (proof 0 and 200.1, W = 0, base factor 0, water −0.000002 rejected, water −0.000001 set to 0, share sum 0.9998 with TARGET_SHARE, CASK without dump proof), the Product A formula (FIXED_VOLUME, shares not adding up to 1) passing C-12 with its reference case, and the rounding of C-13 at the half (1.005 → 1.01).

**FR-CALC-02 — Multiple alcohols (M, Phase 1).** The app asks for the actual proof of each alcohol in the formula before calculating. This covers products with different alcohol types and proofs, including the whiskey dump total entered as WG and initial proof (C-11).
- AC1: In the preview, an alcohol without an actual proof uses the formula proof and is flagged (C-8). The "Create batch" button stays disabled until every alcohol has an actual proof with `0 < proof ≤ 200` and the calculation passes C-12.

**FR-CALC-03 — Theoretical vs actual (S, Phase 2).** For each ingredient the batch shows the calculated quantity, the actual quantity added and the deviation in %.
- AC1: A deviation above ±1 % is highlighted. It is a visual alert only and does not block.

### 6.4 Batch management (BATCH)

**FR-BATCH-01 — Create batch (M, Phase 2).** The SUPERVISOR creates a batch from product, sizing input, actual proofs and tank (free text, since tank availability varies).
- AC1: The batch is created in DRAFT status with the formula version in force and the calculated sheet.
- AC2: Creation takes ≤ 2 minutes from product selection.

**FR-BATCH-02 — Internal consecutive (M, Phase 2).** The format is `{PRODUCT-CODE}-NNNN` (e.g. `PRODUCT-A-0343`). It is continuous, never resets and is unique per product.
- AC1: Two batches created at the same time for the same product never get the same number (transactional lock).
- AC2: The starting number is configurable per product for migration. Products that already have a consecutive (e.g. Product A at #342) continue from the last used number. New products start at 0001.
- AC3: Cancelled batches keep their number, which is never reused.

**FR-BATCH-03 — Record additions as events (M, Phase 2).** The batch has one *planned line* per formula ingredient with the calculated quantity. Each real addition is an *addition event*: ingredient, quantity, unit, actual proof (alcohols), date and time, user and an optional note. The source tank is not recorded. The actual consumption of an ingredient is the sum of its events.
- AC1: Events can be recorded on different days and several times for the same ingredient. The batch stays IN_PROGRESS and no data is lost when the app is closed.
- AC2: Planned additions can only use ingredients of the formula.
- AC3: **Corrective additions** can only use the alcohols of the formula or water. For products without water, the correction diluent of the product is used instead (Product A: coffee or GNS).
- AC4: An event recorded after an ABV reading was approved is marked as corrective automatically and invalidates that reading (FR-MEAS-07 AC6). No reason is required.

**FR-BATCH-04 — the inventory system data (M, Phase 2).** Manual entry of the INV batch number, the INV wine gallons and the INV tank.
- AC1: The three fields are mandatory to close.
- AC2: If the INV WG differs from W by more than 2 %, the app shows a warning to catch typing errors. It does not block.
- AC3: Once entered, the INV WG is the official batch volume for documents, losses and reports (C-7, FR-DOC-03, FR-REP).

**FR-BATCH-05 — Closing checklist (M, Phase 2).** A batch can close only if all of the following are present: every addition, the actual proof of each alcohol, the INV data, the mandatory measurements with their photos (FR-MEAS-02), a final ABV within tolerance (FR-MEAS-07), confirmation that filtration is complete and the supervisor signature. Closing means the **documentation is complete**; it does not approve the product. Approval is the release (FR-REL).
- AC1: The close action lists every missing item and keeps the batch open (no partial close).
- AC2: The signed Master Distiller tasting form is not required for closing. It can be attached later (FR-BATCH-09).

**FR-BATCH-06 — Closed batch is read-only (M, Phase 2).**
- AC1: After CLOSED no field can be edited from the UI or the API.
- AC2: The only change allowed on a closed batch is adding attachments (FR-BATCH-09).

**FR-BATCH-07 — Cancel batch (M, Phase 2).** Allowed from DRAFT, IN_PROGRESS or READY_TO_CLOSE with a mandatory reason. No documents are generated.
- AC1: A batch in status CLOSED, REOPENED or CANCELLED cannot be cancelled: the UI does not offer the action and the API rejects it.
- AC2: Only the SUPERVISOR can cancel. The action cannot be confirmed without a reason, and the reason, user, date and time are stored in the audit log (FR-AUD-01).
- AC3: Cancelling generates no PDF and sends no batch-closed email. The batch stays searchable with status CANCELLED and its number is not reused (FR-BATCH-02 AC3).

**FR-BATCH-08 — Controlled reopen of a closed batch (S, Phase 2).** The SUPERVISOR reopens with a mandatory reason and the PIN. Reopening creates a new batch revision that must be signed again (FR-DOC-06). Re-closing regenerates the PDFs with suffix `_Rev1`, `_Rev2`, and so on. Previous revisions, documents, signatures and release decisions are kept, and Production and Quality are notified again. The effect on the release is set in FR-REL-05.
- AC1: Reopening a batch whose release is AWAITING_ENDORSEMENT or APPROVED suspends the release (SUSPENDED) in the same transaction, before any data can be edited.
- AC2: The reopen screen shows the current release status and asks the Supervisor to confirm that it will be suspended.

**FR-BATCH-09 — Attach files after closing (M, Phase 2).** The SUPERVISOR can upload files to a closed batch, for example the signed tasting form, an extra photo or a document. The file is only stored with the batch.
- AC1: The file is saved in the batch folder under `attachments/` with the name `{BATCH}_{type}_{yyyymmdd-hhmmss}_{uuid8}.{ext}` (`uuid8` = first 8 characters of a random UUID). The identifier makes a collision unlikely but does not exclude it, so the file is always created **without overwrite** (Graph `@microsoft.graph.conflictBehavior=fail`). On a name conflict the app generates a new identifier and tries again, up to 5 times; after that the upload is reported as failed and no existing file is changed, and it is listed on the batch page with its type, uploader and date.
- AC2: Uploading does not regenerate any PDF, does not change the batch status, does not reopen the batch and does not send a notification.
- AC3: Accepted types are JPG, PNG, HEIC and PDF, up to 20 MB each. The upload works from the phone (camera or file) and from the desktop.
- AC4: Attachments are append-only: they cannot be deleted or replaced from the app.

### 6.5 Measurements and evidence (MEAS)

**FR-MEAS-01 — Guided capture from the phone camera (M, Phase 2).** The app takes a photo or picks one from the gallery and links it to the measurement. Every capture step shows, in large text, **which reading is expected and which values to read from it**, so a Density/SG photo is never recorded as ABV or the other way round:

| Step label shown | Instrument and screen | Values to read |
|---|---|---|
| **Reading 1 of 2 — DENSITY & SG** | density meter, sample *before* distillation (AOAC and Proof show "—") | Density (g/cm³), App. SG, cell temperature |
| **Reading 2 of 2 — ABV & PROOF** | density meter / alcohol analyzer, distillate | AOAC ABV (% v/v), Proof 60 °F, cell temperature |
| **Reading 1 of 1 — ABV, PROOF, DENSITY & SG** | density meter / alcohol analyzer, spirit + water products | ABV, proof, density, SG, cell temperature |
| Optional — BRIX | Refractometer | Brix (%) |
| Optional — pH | pH meter | pH, temperature |

- AC1: The step label and the list of values stay visible next to the photo while the values are typed or verified. The form shows only the fields of that reading.
- AC2: Consistency checks warn before saving: in a DENSITY & SG step an ABV value is not accepted; in an ABV & PROOF step, proof must equal 2 × ABV ± 0.2; density and SG must be between 0.70 and 1.40.
- AC3: Photos are compressed to ≤ 1 MB with the screen digits still readable, and are stored in the batch `images/` folder with the name `{BATCH}_{KIND}_{n}.jpg`, where KIND is the reading (e.g. `DENSITY-SG`, `ABV-PROOF`).
- AC4: A photo can be retaken or reassigned to the correct reading before the batch is closed.

**FR-MEAS-02 — Mandatory measurements by product type (M, Phase 2).**

| Product type | Mandatory (value + photo) | Optional |
|---|---|---|
| SPIRIT_WATER (alcohol + water only) | density meter / alcohol analyzer: ABV %, proof, density, SG | Brix, pH |
| FLAVORED (sugar, coffee, flavors) | 1) density meter: density + SG; 2) DMA after distillation: ABV % + proof | Brix, pH |

- AC1: The batch cannot close without the mandatory values and their photos.
- AC2: Values are typed in their native units: ABV in % v/v (e.g. 24.80), proof, density in g/cm³ (4 decimals), SG (4 decimals), pH (2 decimals), Brix (1 decimal) and the cell temperature.

**FR-MEAS-03 — In-app spec indicator (S, Phase 2).** When a product has specs, each value is shown as In spec, Out of spec or No spec.
- AC1: Out of spec shows a visible badge on the batch and in the list. It does not send email and does not block closing. **The exception is ABV, which always blocks (FR-MEAS-07).**
- AC2: Specs other than ABV that are marked as acceptance criteria (SG, density, pH, Brix) only show a warning ("Out of spec — acceptance criterion"). They never block signing, closing or release.
- *Extending specs to all products and making them blocking is a future improvement (Phase 4) that depends on a proposal from Blending.*

**FR-MEAS-04 — Signed Master Distiller form in the complete PDF (S, Phase 2).** If the signed tasting form (FR-MD-02) is attached before closing, it is included in the complete PDF. If it is attached after closing, it is only stored in the folder (FR-BATCH-09).
- AC1: A signed form attached before closing appears complete in the Complete PDF of that revision, after the photos.
- AC2: A signed form attached after closing is listed on the batch page and stored in `attachments/`, and the SHA-256 of the Complete PDF does not change.
- AC3: If no signed form is attached, the batch can still close and the Complete PDF is generated without it (FR-BATCH-05 AC2).

**FR-MEAS-05 — Manual entry when the photo is illegible (M, Phase 2).** If the photo is blurred, has glare or the digits cannot be read, the SUPERVISOR marks it as "Illegible" and types the values by hand.
- AC1: The photo is **always saved**, even when it is marked illegible.
- AC2: The measurement is stored with the source `MANUAL — PHOTO ILLEGIBLE` and a mandatory short note, and the Specs PDF shows that mark next to the value.
- AC3: A measurement marked this way satisfies the closing checklist.

**FR-MEAS-06 — Assisted reading of instrument photos (S, Phase 3).** The app reads the values from the photo and shows them next to it under the step label of FR-MEAS-01, so the SUPERVISOR only verifies them.
- AC1: Nothing is saved until the SUPERVISOR confirms or corrects each value.
- AC2: If the photo does not match the expected reading (for example an ABV screen during the DENSITY & SG step), the app says which reading it detected and asks to retake or reassign the photo.
- AC3: If the values cannot be read, the app falls back to FR-MEAS-05: manual entry, with the photo saved.
- AC4: On a test set of 50 real photos, at least 95 % of the values are read correctly.

**FR-MEAS-07 — ABV tolerance check (M, Phase 2).** For every product, with or without specs, the app compares the measured ABV with the target ABV (rule C-9). The tolerance is a fixed general rule of ±0.3 % v/v. It is not editable in the app; a change is made by the development team as a configuration change.
- AC1: If the ABV is outside the range, the app shows a blocking alert with the measured value, the target and the accepted range (e.g. "ABV 24.65 % — accepted 24.70 – 25.30 %").
- AC2: While the last ABV reading is out of tolerance, the batch cannot move forward: the tasting form cannot be generated, the batch cannot be signed and it cannot be closed. There is no override.
- AC3: The batch stays blocked until the correction is made. To continue, the SUPERVISOR enters a new ABV reading, either with a **new photo** or as a **manual correction** of the value. If alcohol or water was added to correct the batch, it is recorded as a new addition row.
- AC4: An out-of-tolerance reading **is stored** in the database and in the batch history with status REJECTED: value, photo, date, user and the corrective action taken. It **does not appear in any PDF**. Only the approved reading counts as the final ABV.
- AC5: The check also applies to values typed manually because the photo was illegible (FR-MEAS-05).
- AC6: If an addition is recorded after an ABV reading was approved, that reading changes to status INVALIDATED and the batch is blocked again until a new reading is approved. The block is evaluated on the server, so it holds across sessions and devices.

### 6.5.1 Master Distiller tasting form (MD)

**FR-MD-01 — Pre-filled tasting form (M, Phase 2).** From the batch page, the SUPERVISOR generates the *Quality Control Tasting Analysis* form, filled in and ready to print, based on the template `Documentos/Quality Control Tasting Analysis_v2 (template).xlsx` (logo, layout and sensory sections unchanged).

| Form field | Source |
|---|---|
| Product | Product name |
| Date | Batch date |
| Alcohol type | Product alcohol type (e.g. Vodka, Whiskey, RTD) |
| Tank # | Batch tank |
| WG | Batch WG |
| Barrel # | Barrel numbers, optional (whiskey) |
| Target proof *(was "Entry proof")* | Formula target proof |
| PG | Batch PG (C-6) |
| Batch # | Internal consecutive (e.g. `PRODUCT-A-0343`) |
| INV Batch # *(new)* | the inventory system batch number, if already entered |
| Physical/Chemical readings — Other | Latest DMA reading (ABV / proof), if already captured |
| QR code *(new)* | Link to the batch page, to attach the signed form |
| Footer *(new)* | "Generated by App_Web Blending", batch number, date and time |
| Sensory analysis, notes, comparison, Approved By | Left blank for the Master Distiller |

- AC1: The form can be generated at any status from IN_PROGRESS onwards, as many times as needed, including before the ABV is measured. Fields not yet available print blank. Generation is blocked only while the last ABV reading is REJECTED or INVALIDATED (FR-MEAS-07).
- AC2: The PDF fits on one Letter page and prints legibly in black and white.
- AC3: The generated file is stored in the batch folder as `{BATCH}_TastingForm.pdf`. Generating it again, also after closing, creates a new version (`{BATCH}_TastingForm_v2.pdf`, `_v3`…) and never deletes the previous one.

**FR-MD-02 — Attach the signed tasting form (S, Phase 2).** The signed form is attached as a photo or PDF scan with type TASTING_FORM_SIGNED, before closing (FR-MEAS-04) or after closing (FR-BATCH-09).
- AC1: Scanning the QR code on the printed form opens the batch upload screen directly (after sign-in).

### 6.5.2 Release — OK to pack (REL)

**FR-REL-01 — Documentation status and release status (M, Phase 2).** Each batch has two independent statuses: the documentation status (DRAFT … CLOSED, §4.1) and the release status (PENDING → AWAITING_ENDORSEMENT → APPROVED, or REJECTED or SUSPENDED, diagram 12).
- AC1: A new batch starts with release PENDING. The Supervisor's OK to pack can be recorded only when the documentation of the current revision is CLOSED **and** its documents status is COMPLETE (FR-DOC-07 AC2). With documents PENDING or FAILED the approve button is disabled and the reason is shown.
- AC2: The batch list and the batch page show both statuses, and both can be used as search filters.

**FR-REL-02 — Master Distiller decision (M, Phase 2).** The Blending Supervisor records the Master Distiller's decision (Approved or Rejected) with the date, a note and the signed tasting form attached. The note is mandatory when the decision is Rejected (it is the reason sent by email, FR-REL-04) and optional when it is Approved.
- AC1: Recording the decision requires the PIN.
- AC2: The decision can be recorded before or after closing. If it is recorded before closing and is Rejected, the release becomes REJECTED as soon as the batch closes.
- AC3: Each decision stores the *content version* of the batch at the time it was recorded. Any change that affects the product (a new addition event, a changed quantity or proof, or a new, approved or invalidated measurement) increases the content version, and the current decision becomes STALE, **also before the first closing**. The batch page shows "tasting decision out of date".
- AC4: The release (FR-REL-03) and the rule "Rejected before closing → REJECTED at closing" use only a decision whose content version equals the current one. A STALE decision is kept in the history but has no effect; a new tasting is needed.

**FR-REL-03 — OK to pack with two approvals (M, Phase 2).** OK to pack needs the approval of the Blending Supervisor and then the endorsement (visto bueno) of the Bottling Manager. The release becomes APPROVED only when both are recorded.
- AC1: The Supervisor's approval requires the PIN, a Master Distiller decision of Approved valid for the current revision and the current content version (FR-REL-02 AC3–AC4), and documents COMPLETE.
- AC2: When the Supervisor approves, the Bottling Manager receives an email with a link to the batch. The endorsement requires the Bottling Manager's PIN.
- AC3: The endorsement must be given by a different user from the one who approved.
- AC4: The release decisions are stored in a separate file `{BATCH}_Release.pdf` in the batch folder. The closed documents are not regenerated.
- AC5: When the release becomes APPROVED, Production and Quality receive an email.
- AC6: Every release decision and its evidence (signed tasting form) are linked to a batch revision. A decision applies only to the revision it was recorded on, and the release PDF names that revision.

**FR-REL-04 — Rejected product (M, Phase 2).** If the Master Distiller rejects the product, the release becomes REJECTED and Production and Quality receive an email with the reason.
- AC1: The documentation stays CLOSED and its data does not change.
- AC2: The batch page and the reports show the batch as REJECTED. What is done with the product (rework or a new batch) is decided outside the app.

**FR-REL-05 — Release suspended by a reopen (M, Phase 2).** When a batch with release AWAITING_ENDORSEMENT or APPROVED is reopened (FR-BATCH-08), the release becomes SUSPENDED: the previous OK to pack is no longer valid and the product must not be packed until a new approval.
- AC1: The Bottling Manager, Production and Quality receive an email saying the OK to pack is suspended, with the reason of the reopen.
- AC2: After the new revision is closed with documents COMPLETE, the release returns to PENDING. The Supervisor's approval and the Bottling Manager's endorsement are always repeated for the new revision.
- AC3: The Master Distiller decision is repeated when the reopen changes the product: additions, quantities or measurements. When only documentary data changes (INV number, tank, notes, typing errors), the Supervisor may carry the previous decision to the new revision with the PIN and a note. The carry-over is stored as a new decision linked to the new revision. Rule confirmed by the Blending Supervisor and Quality (Q-18).
- AC4: A batch with release REJECTED can be reopened to correct its documentation; the release stays REJECTED.
- AC5: The release history shows every decision with its revision. Previous decisions are never deleted or edited.

### 6.6 Signature and documents (DOC)

**FR-DOC-01 — Electronic signature (M, Phase 2).** The SUPERVISOR uploads a signature image once in their profile. On close, the app stamps the signature image, full name and date/time on the documents. The Blending Supervisor has approved this mechanism as valid for the batch records.
- AC1: Signing always requires the personal PIN and an explicit confirmation ("I confirm the data is correct"), even if the session is active.
- AC2: Only the user who owns the signature can apply it.

**FR-DOC-06 — Signature act and immutable snapshot per revision (M, Phase 2).** When a revision is signed, the app builds a **complete snapshot** of it and stores it read-only in BATCH_REVISION: the inputs (product, formula version, sizing mode and value, target or dump proof, actual proofs, tank), the calculated quantities, every addition, the INV data, the approved final measurements and spec results, the attachments with their SHA-256, the formula, spec, loss and template versions, the tolerance and the engine version. The working tables of the batch may change in a later revision, but a previous revision is always rebuilt from its snapshot, never from the working tables. The snapshot is serialized as canonical JSON (RFC 8785: sorted keys, no spaces, UTF-8, decimals as strings in one normalized form (AC5), dates in UTC ISO 8601) and its SHA-256 is the hash of the signature act. The signature act stores the signer, date and time, confirmation text, revision number and that hash.
- AC1: After signing, the data of that revision cannot change. Any change requires a new revision and a new signature.
- AC2: The batch page shows every revision with its signature act, and the hash can be recomputed to prove the data was not changed.
- AC3: Recomputing the hash of a stored snapshot gives the same value on any server and in any later version of the app.
- AC4: The PDFs of a revision are rendered from its snapshot. After a reopen, the PDFs and the page of a previous revision show exactly the data that was signed.
- AC5: Every decimal enters the snapshot in one normalized form: plain notation with no exponent, no `+` sign, no trailing zeros, no decimal point when the value is whole, one digit before the point, and `0` for zero (never `-0`). So `1`, `1.0` and `1.00` are all written `1`, `0.50` is written `0.5` and `1E+3` is written `1000`. No significant digit is removed, and the way a value was typed is not part of the hash. An automated test confirms that equivalent values give the same hash.

**FR-DOC-02 — Batching Record PDF (M, Phase 2).** Based on OP-013 rev. Feb-24 (structure may be modernized). Header: Date, Cellar operator, Tank, Product, Initial proof, Filtration complete (OK to pack is recorded in the release, FR-REL-03). Table: one row per ingredient with date, quantity, unit, proof (alcohols), initials and notes, plus the WG and PG totals. No filtration section.
- AC1: The header shows the six fields of this requirement. The document has no OK to pack field and no filtration section.
- AC2: Every ingredient of the formula has exactly one row with date, quantity, unit, initials and notes, and alcohols also show the proof. If an ingredient had more than one addition event (for example a corrective addition), the row shows the sum of the quantities, the date of the last event and, for alcohols with different proofs, the proof `Σ PG / Σ WG × 100`. The events stay on the batch page (Q-20).
- AC3: The table has no temperature column (Q-19).
- AC4: The WG and PG totals equal the signed snapshot at 2 decimals (C-13), and the PG total is labelled PG consumed (FR-DOC-03 AC3).

**FR-DOC-03 — Log_Batch PDF (M, Phase 2).** It reproduces **exactly** the approved OP-004 layout: labels, order, sections and the "Instructions for entering into the inventory system" text. It is filled as follows:

| Log_Batch field | Source |
|---|---|
| Operator | Signing user |
| Recipe Name | Product / formula name |
| Total WG of Batch | INV WG (official volume) |
| Batching Date | Batch date |
| Batch Number | INV batch number |
| Destination/Blending Tank | Tank |
| Final Proof Batch | Measured final proof: approved DMA reading (C-6) |
| Consumed/Blended Spirits rows | Per alcohol: spirit type, PG used, proof. *Tank Name* is left blank (source tank not recorded) |
| Total PG of Batch | PG official: INV WG × target proof / 100 (decision Q-8, accepted by Quality and the inventory system owner, Q-17) |
| Notes | Product, internal number (e.g. "Product A Batch # 343"), date |
| Operator Signature | Signature image |
| Unused fields (§2.3) | Left blank |

- AC1: Quality reviews and accepts the generated Log_Batch against the approved form before go-live (sign-off recorded).
- AC2: Before go-live, Quality and the person responsible for the inventory system entries accept that *Total PG of Batch* uses the target proof while *Final Proof Batch* is the measured proof. Accepted on 2026-11-17 (Q-17); the written sign-off is stored with the AC1 sign-off. The two can differ by up to the ABV tolerance (C-9): for example, 1,000 WG at target 50 and measured 50.4 gives 500 PG by target and 504 PG by measurement.
- AC3: The app names four PG values and never mixes them in one report column: **PG theoretical** (`Σ PG_i`, the Total PG of C-6; equal to `W × target / 100` with TARGET_SHARE, and higher with FIXED_VOLUME for Product A); **PG consumed** (Σ PG of the alcohols actually added); **PG official** (`INV WG × target / 100`, Log_Batch); **PG measured** (`INV WG × measured final proof / 100`, information only). Every report and export states which one it uses.

**FR-DOC-04 — Specs PDF (M, Phase 2).** It shows each parameter with its measured value, target, low, high and status, plus the photos.
- AC1: There is one row per measured parameter, with the measured value, target, low, high and status (In spec, Out of spec or No spec, FR-MEAS-03), taken from the spec version of the signed revision.
- AC2: A parameter without a spec shows its measured value and the status No spec, with target, low and high left blank.
- AC3: Every measurement photo appears with its reading label, including photos marked illegible, and manual values show the mark of FR-MEAS-05 AC2.

**FR-DOC-05 — Complete PDF (M, Phase 2).** One file that merges the Batching Record, Log_Batch, Specs, all photos and the signed tasting form if it was attached before closing.
- AC1: All 4 PDFs are generated within 30 s of closing.
- AC2: The PDFs are A4/Letter (configurable) and print legibly in black and white.

**FR-DOC-07 — Reliable closing (M, Phase 2).** Closing is one database transaction: the revision is frozen with its snapshot, the signature act is stored, the documentation status becomes CLOSED, the documents status becomes PENDING and the follow-up jobs (render PDFs, upload, notify) are written to an outbox table. A separate worker runs the jobs with retries. Each job has an idempotency key (batch + revision + job type), so each job exists only once and a retry never creates duplicate files. Email is **at least once**, and the app keeps three facts apart: *job unique* (one outbox row per key, guaranteed by PostgreSQL), *send accepted* (n8n/EWS answered OK) and *delivered to the recipient* (not tracked by the app).
- AC1: If the worker or the server stops in the middle of a closing, after the restart the documents are completed and the email is sent. If it stops after n8n accepted the email but before the job was marked DONE, the retry sends the same idempotency key and the n8n workflow discards it as already sent (n8n keeps the sent keys for 30 days).
- AC2: The batch page shows the documents status (PENDING, COMPLETE or FAILED). After 3 failed attempts the job is FAILED, the SUPERVISOR is alerted and a retry button is shown.
- AC3: The email is sent only after the 4 PDFs are stored.
- AC4: Before each send the job is marked SENDING. A duplicate is possible only if n8n or EWS fails after EWS accepted the message and before n8n stored the key. This case is accepted: every email carries `{BATCH} Rev {n}` in the subject so a duplicate is recognized, and the job shows "sent, result uncertain" for the Supervisor to check.
- AC5: The batch page shows, for each email, the job status and the time n8n accepted it. The app does not claim delivery to the inbox.

### 6.7 Storage and organization (STOR)

**FR-STOR-01 — Folder structure (M, Phase 2).** Each batch is stored in `Productos/<Product Name>/<INTERNAL-NUMBER>/` with `{BATCH}_BatchingRecord.pdf`, `{BATCH}_LogBatch.pdf`, `{BATCH}_Specs.pdf`, `{BATCH}_Complete.pdf`, `{BATCH}_TastingForm.pdf`, an `images/` folder and an `attachments/` folder (files added after closing).
- AC1: If the product folder does not exist, the app creates it.
- AC2: Each batch has exactly one folder, and two batches never share one.
- AC3: Excel files are not generated.
- AC4: For every stored file the app keeps the storage item id, SHA-256, size and type. A nightly check compares them with OneDrive and reports any missing or changed file (M-11).

**FR-STOR-02 — Storage location abstraction (M, Phase 0).** The app stores in the Supervisor's OneDrive through Microsoft Graph. Storage can be OneDrive or SharePoint, depending on the deployment. The change to SharePoint is a configuration change plus a copy script, with no code changes.
- AC1: The storage location is selected by configuration; replacing the storage adapter requires no change in the business code.
- AC2: When SharePoint is available (not before), a documented migration script moves all folders and updates the stored links, with a verification report. This criterion is scheduled with the SharePoint migration of the Phase 4 backlog and is not an exit criterion of Phase 0.

**FR-STOR-03 — Retention (M, Phase 2).** Records are kept indefinitely until further notice (Q-3). The app does not delete closed batches.
- AC1: No role, including ADMIN, has a function in the UI or the API to delete a closed batch or its revisions, signature acts, release decisions, documents or attachments.
- AC2: No scheduled job deletes batch records or files.
- AC3: A retention period can only be applied after a new instruction changes this rule and this requirement is updated in a new version of this document.

**FR-STOR-04 — Folder permissions (M, Phase 2).** In OneDrive, Production, Quality and the Bottling Manager have **read-only** access to the `Productos/` folder. Only the app (through its Entra app) and the Blending Supervisor can write.
- AC1: A test with a VIEWER account confirms that files cannot be modified, renamed or deleted from OneDrive.

### 6.8 Notifications (NOTI)

**FR-NOTI-01 — Batch closed email (M, Phase 2).** When a batch closes, the app sends an email to the Production and Quality lists through the existing EWS channel (n8n). The email contains the product, internal number, INV number, date, tank, WG, final proof, measured ABV/SG/density, spec status and a link to the batch page in the app. The batch page also links to the folder.
- AC1: 100 % of closed batches are notified within 5 minutes.
- AC2: If sending fails, the app retries 3 times. If it still fails, it shows "notification failed" and offers a resend button.
- AC3: The email contains no attachments.
- AC4: The release emails (FR-REL-03, FR-REL-04) use the same channel and the same retry rules.

**FR-NOTI-02 — Distribution list management (M, Phase 2).** The SUPERVISOR edits the recipients without code changes.
- AC1: The SUPERVISOR adds and removes addresses of the Production and Quality lists in the app, and the change applies to the next notification without a restart or a deployment.
- AC2: An address with an invalid format is rejected, and a list cannot be saved empty.
- AC3: Every change is stored in the audit log with the previous and new recipients (FR-AUD-01). Other roles cannot edit the lists: the API returns 403.

### 6.9 Mobile use (MOB)

**FR-MOB-01 — Responsive PWA (M, Phase 2).** Every SUPERVISOR capture flow (create, additions, INV data, measurements, photos, sign and close) and every consultation works on a 375 px wide phone screen, on plant WiFi or mobile data, from outside the company network.
- AC1: The main actions have touch targets of at least 44 px and are reachable with one hand.
- AC2: The app can be installed on the home screen (PWA).

**FR-MOB-02 — Connectivity tolerance (S, Phase 2).** Unsaved form input survives a brief loss of connection: it is kept locally and retried. Full offline mode is not required.
- AC1: If the connection is lost for up to 5 minutes while a form is being filled in, the typed values stay on screen and survive a page reload on the same device.
- AC2: While the data is pending, the screen shows "Not saved - waiting for connection". When the connection returns, the data is sent without retyping and the screen shows "Saved".
- AC3: A retry never creates a duplicate addition or measurement.
- AC4: Signing, closing and any action that requires the PIN stay disabled without a connection.
- AC5: The local copy is deleted when the server confirms the data and when the user signs out.

### 6.10 Consultation and reports (REP)

**FR-REP-01 — Basic batch search (M, Phase 2).** Search by internal number, INV number, product, tank, date range and status.
- AC1: Any batch can be found and its Complete PDF opened in < 1 minute (traceability target).

**FR-REP-02 — Batches per period/product (M, Phase 3).** Shows the count, WG and PG per product and per period (week, month, custom range).
- AC1: The report counts only batches in status CLOSED, using the current revision, so a reopened batch is never counted twice. REOPENED and CANCELLED batches are excluded.
- AC2: A batch belongs to the period of its batch date. Weeks run from Monday to Sunday, and a custom range includes its first and last day.
- AC3: WG is the INV WG and PG is the PG official (FR-DOC-03 AC3), and the report states it.
- AC4: The totals per product and per period equal the sum of their batches at 2 decimals (C-13).

**FR-REP-03 — Associated losses (M, Phase 3).** Shows the expected loss in WG and PG per batch, product and period, by loss category.
- AC1: `Loss WG = INV WG × loss %` (C-7) and `Loss PG = Loss WG × target proof / 100`, with the loss % stored in the signed revision, so a later change of category does not alter past batches. Example: 1,000 INV WG at 3 % and target proof 80 gives 30 WG and 24 PG.
- AC2: The totals per batch, product, period and loss category agree with each other at 2 decimals (C-13).
- AC3: The report uses the batches of FR-REP-02 AC1 and is labelled "Expected loss", because the app does not measure the real loss.

**FR-REP-04 — Material consumption (M, Phase 3).** Shows the actual quantity per material (GL and LB) per period and product, compared with the theoretical quantity.
- AC1: The actual quantity is the sum of the addition events, including corrective additions. The theoretical quantity is the calculated quantity stored in the signed revision.
- AC2: GL and LB are reported separately and are never added together.
- AC3: `Deviation % = (actual − theoretical) / theoretical × 100`. When the theoretical quantity is 0, the deviation shows "n/a".
- AC4: The report uses the batches and periods of FR-REP-02 AC1 and AC2.

**FR-REP-05 — Export (S, Phase 3).** Every report can be exported to CSV and PDF.
- AC1: The export contains the same filters, rows and totals shown on screen.
- AC2: The CSV is UTF-8 with a header row and opens in Excel with accents and decimals intact.
- AC3: The PDF shows the report name, filters, date and time, the user who generated it and the PG value used (FR-DOC-03 AC3).

---

### 6.11 Audit log (AUD)

**FR-AUD-01 — Application audit log (M, Phase 0).** The log table and the user and role events are built in Phase 0, because user administration (FR-AUTH-03) already needs them; every later module adds its events to the same log. The app records every sensitive action in an audit log: changes to quantities, proofs and measurements (including status changes), cancellations and their reasons, formula versions and activations, signatures, closings, reopenings, release decisions, attachments, and changes of users and roles. Each entry stores the user, date and time, action, record affected, previous value, new value and reason when there is one.
- AC1: The log is append-only: no user can edit or delete entries.
- AC2: Only the Blending Supervisor (ADMIN) can consult and export the log.
- AC3: The technical server logs do not replace this audit log.

## 7. Non-functional requirements

| ID | Category | Requirement | Acceptance criterion |
|---|---|---|---|
| NFR-01 | Performance | Screens respond quickly | p95 < 2 s for page loads and calculations, on 4G |
| NFR-02 | Performance | Document generation | 4 PDFs in ≤ 30 s |
| NFR-03 | Availability | Service hours | ≥ 99 % monthly availability, 6:00–20:00 local, Monday to Saturday |
| NFR-04 | Security | Transport | HTTPS only (TLS 1.2+) with HSTS; no secrets in the repository |
| NFR-05 | Security | Sessions | Cookies are HttpOnly, Secure and SameSite=Lax; tokens and PINs are stored hashed; every state-changing request carries a CSRF token |
| NFR-06 | Security | Hardening | Rate limits per email and per IP on sign-in links and PIN; uploads limited to JPG, PNG, HEIC and PDF up to 20 MB; security headers (CSP, HSTS); DB not exposed to the internet; dependency updates monthly |
| NFR-07 | Backup | Recovery | **Cross backup at no extra cost:** nightly DB dump kept on the self-hosted server (30 copies) and an encrypted copy in OneDrive. The batch files (photos, PDFs) are copied nightly from OneDrive to the self-hosted server with **versioned, incremental snapshots** (e.g. restic): 30 daily and 12 monthly snapshots, so a file deleted or corrupted in OneDrive can be recovered from an earlier snapshot; a deletion in OneDrive is never propagated to existing snapshots. The backup repository is only writable by the backup job, and its integrity is checked weekly (`restic check`). On the OneDrive side, version history and the recycle bin are kept on. Enable server snapshots if the hosting plan includes them. Full restore (DB + files) tested once per quarter (RPO 24 h, RTO 4 h). **Scope by phase:** Phase 0 delivers and tests the database part (dump, encrypted OneDrive copy, weekly integrity check, restore of the database within RTO 4 h); the file snapshots and the full restore of DB + files are delivered in Phase 2, when batch files exist |
| NFR-08 | Data integrity | Closed records | Closed batch data is immutable; only append-only attachments are allowed (FR-BATCH-06, FR-BATCH-09). Every timestamp is stored in UTC and shown in plant time, **America/Chicago** (Central time), with daylight saving time handled automatically |
| NFR-09 | Usability | Language | UI in English; numbers in US format (1,234.56) |
| NFR-10 | Compatibility | Devices | Latest Chrome and Edge on desktop; Chrome on Android and Safari on iPhone. Photos from iPhone (HEIC) and Android (JPG) are accepted and stored as JPG |
| NFR-11 | Maintainability | Quality | Calculation engine unit-test coverage ≥ 90 %; CI runs the tests on each commit |
| NFR-12 | Scalability | Volume | Supports 400+ formulas and 1,000 batches/year with no degradation; adding a module does not require redesign |
| NFR-13 | Cost | Budget | No new paid licenses; runs on the existing self-hosted server |
| NFR-14 | Observability | Logs | Errors and failed notifications are logged and visible to the SUPERVISOR |

---

## 8. Architecture (proposed)

### 8.1 Component view

```mermaid
%% App_Web Blending - Component diagram (UML-style, Mermaid flowchart)
%% Version: 2.0 | Date: 2026-11-17 | Owner: Blending Supervisor
flowchart LR
    subgraph Clients["Clients (browser / PWA)"]
        UI1["[component]<br/>Desktop Web UI"]
        UI2["[component]<br/>Mobile PWA<br/>camera capture"]
    end

    subgraph SERVER["Server (Docker Compose)"]
        RP["[component]<br/>Reverse Proxy<br/>HTTPS / TLS"]
        subgraph API["Backend API"]
            AUTH["[component]<br/>Auth Service<br/>magic link + sessions"]
            FORM["[component]<br/>Formula Service<br/>catalog, versions, import"]
            CALC["[component]<br/>Calculation Engine<br/>PG / WG / factors"]
            BATCH["[component]<br/>Batch Service<br/>lifecycle, numbering"]
            MEAS["[component]<br/>Measurement Service<br/>values, photos, specs"]
            DOC["[component]<br/>Document Generator<br/>HTML to PDF"]
            REP["[component]<br/>Reporting Service"]
            REL["[component]<br/>Release Service<br/>MD decision, OK to pack"]
            AUD["[component]<br/>Audit Log<br/>append-only"]
            STO["[component]<br/>Storage Adapter<br/>OneDrive now, SharePoint later"]
            NOTI["[component]<br/>Notification Service"]
        end
        WK["[component]<br/>Worker<br/>outbox jobs with retries"]
        DB[("PostgreSQL<br/>incl. outbox table")]
        N8N["[component]<br/>n8n<br/>existing EWS mail workflow"]
        BK["[component]<br/>Backup job"]
    end

    subgraph External["External systems"]
        OD[("OneDrive / SharePoint<br/>via Microsoft Graph<br/>Entra app: PENDING IT authorization")]
        EWS["Company mail<br/>EWS"]
        INV["the inventory system<br/>manual entry, no API"]
    end

    UI1 --> RP
    UI2 --> RP
    RP --> AUTH
    RP --> FORM
    RP --> BATCH
    RP --> MEAS
    RP --> REP
    BATCH --> CALC
    FORM --> CALC
    BATCH -- "close: revision + outbox jobs<br/>in one transaction" --> DB
    WK -- "poll jobs" --> DB
    WK --> DOC
    WK --> NOTI
    MEAS --> STO
    DOC --> STO
    AUTH --> NOTI
    NOTI --> N8N
    N8N --> EWS
    STO --> OD
    RP --> REL
    REL --> BATCH
    REL --> NOTI
    REL --> DB
    BATCH --> AUD
    REL --> AUD
    FORM --> AUD
    AUTH --> AUD
    AUD --> DB
    AUTH --> DB
    FORM --> DB
    BATCH --> DB
    MEAS --> DB
    REP --> DB
    BK --> DB
    INV -. "operator types INV batch #, WG, tank" .-> UI2
```

```mermaid
%% App_Web Blending - Component diagram (UML-style, Mermaid flowchart)
%% Version: 2.1 | Date: 2026-11-20 | Owner: Blending Supervisor
%% Modular monolith, hexagonal approach: modules depend on ports; adapters implement them.
flowchart LR
    subgraph Clients["Clients (browser / PWA)"]
        UI1["[component]<br/>Desktop Web UI"]
        UI2["[component]<br/>Mobile PWA<br/>camera capture"]
    end

    subgraph SERVER["Server (Docker Compose)"]
        RP["[component]<br/>Reverse Proxy<br/>HTTPS / TLS"]
        subgraph API["Backend API (modular monolith)"]
            WEB["[adapter - inbound]<br/>Web API<br/>HTTP routes"]
            subgraph MODULES["Modules: domain and use cases"]
                AUTH["[component]<br/>Auth Service<br/>magic link + sessions"]
                FORM["[component]<br/>Formula Service<br/>catalog, versions, import"]
                CALC["[component]<br/>Calculation Engine<br/>PG / WG / factors"]
                BATCH["[component]<br/>Batch Service<br/>lifecycle, numbering"]
                MEAS["[component]<br/>Measurement Service<br/>values, photos, specs"]
                DOC["[component]<br/>Document Generator<br/>HTML to PDF"]
                REP["[component]<br/>Reporting Service"]
                REL["[component]<br/>Release Service<br/>MD decision, OK to pack"]
                AUD["[component]<br/>Audit Log<br/>append-only"]
                NOTI["[component]<br/>Notification Service"]
            end
            subgraph PORTS["Ports: interfaces owned by the modules"]
                P_REPO["[port]<br/>Repositories"]
                P_STO["[port]<br/>Storage"]
                P_MAIL["[port]<br/>Mail"]
            end
            subgraph ADAPTERS["Adapters - outbound"]
                A_DB["[adapter]<br/>PostgreSQL repositories<br/>incl. outbox"]
                A_STO["[adapter]<br/>Storage adapter<br/>OneDrive now, SharePoint later<br/>temporary server storage until IT authorizes"]
                A_MAIL["[adapter]<br/>Mail adapter<br/>n8n webhook client"]
            end
        end
        WK["[component]<br/>Worker<br/>outbox jobs with retries"]
        DB[("PostgreSQL<br/>incl. outbox table")]
        N8N["[component]<br/>n8n<br/>existing EWS mail workflow"]
        BK["[component]<br/>Backup job"]
    end

    subgraph External["External systems"]
        OD[("OneDrive / SharePoint<br/>via Microsoft Graph<br/>Entra app: PENDING IT authorization")]
        EWS["Company mail<br/>EWS"]
        INV["the inventory system<br/>manual entry, no API"]
    end

    UI1 --> RP
    UI2 --> RP
    RP --> WEB
    WEB --> AUTH
    WEB --> FORM
    WEB --> BATCH
    WEB --> MEAS
    WEB --> REP
    WEB --> REL
    BATCH --> CALC
    FORM --> CALC
    REL --> BATCH
    REL --> NOTI
    AUTH --> NOTI
    BATCH --> AUD
    REL --> AUD
    FORM --> AUD
    AUTH --> AUD

    AUTH --> P_REPO
    FORM --> P_REPO
    BATCH -- "close: revision + outbox jobs<br/>in one transaction" --> P_REPO
    MEAS --> P_REPO
    REL --> P_REPO
    REP --> P_REPO
    AUD --> P_REPO
    MEAS --> P_STO
    DOC --> P_STO
    NOTI --> P_MAIL

    A_DB -. "implements" .-> P_REPO
    A_STO -. "implements" .-> P_STO
    A_MAIL -. "implements" .-> P_MAIL

    A_DB --> DB
    A_STO --> OD
    A_MAIL --> N8N
    N8N --> EWS

    WK -- "poll jobs" --> P_REPO
    WK --> DOC
    WK --> NOTI
    BK --> DB
    INV -. "operator types INV batch #, WG, tank" .-> UI2
```

*Source: `docs/diagrams/03_component.mmd`*

**Recommended stack.** Everything runs in Docker on the existing self-hosted server, next to n8n.
- Backend: **Python + FastAPI**. Python is a good fit for the Excel import (openpyxl), the exact decimal arithmetic and PDF generation from HTML templates (WeasyPrint).
- Database: **PostgreSQL**.
- Frontend: responsive **PWA** built with **React + Vite** (decided on 2026-11-20). It talks to the API over HTTPS; the session cookie and CSRF protection stay on the API side (NFR-05).
- Mail: the existing **n8n EWS** workflow, called through an internal webhook. EWS is used as the mail channel; sending mail through Microsoft Graph is a future improvement for when Exchange Online is contracted.
- Files: **Microsoft Graph** to OneDrive, and later SharePoint, through a **dedicated Microsoft Entra app registration** created by the Blending Supervisor, separate from the Supervisor's other app. **Status: pending IT authorization.** Until it is authorized, development uses a temporary storage adapter on the self-hosted server, with no production data.
- **Modular monolith.** One codebase with modules for auth, formulas, batches, measurements, documents, storage, notifications, release, audit and reports. It runs as two processes: the **API** and a **worker** that executes the outbox jobs (FR-DOC-07). PostgreSQL is also the job queue, so no extra service (Redis, broker) is needed.
- **Hexagonal approach inside each module.** Business rules (domain and use cases, including the calculation engine of §5) do not depend on frameworks, the database or external services. They talk to the outside world only through **ports** (interfaces owned by the module): storage, mail, clock, repositories and the job queue. **Adapters** implement the ports: web API, PostgreSQL, Microsoft Graph or the temporary server storage, n8n EWS. Swapping an adapter (for example, the temporary storage for OneDrive) must not change domain code. Modules call each other only through their public interfaces, not through each other's tables or internals.
- **SOLID principles.** They guide the design and are applied without over-engineering; an abstraction is introduced only when it has a clear use (a real second implementation, a boundary to test, or an external dependency).
  - **S — Single responsibility:** each module, class and function has one reason to change (for example, the calculation engine does not read files or write to the database).
  - **O — Open/closed:** new behavior (a new calculation method, a new document type, a new storage adapter) is added by extending, not by editing stable code.
  - **L — Liskov substitution:** any adapter can replace another for the same port without changing the behavior that callers rely on.
  - **I — Interface segregation:** ports are small and specific to what the caller needs; no module depends on methods it does not use.
  - **D — Dependency inversion:** the domain and use cases depend on ports, never on concrete adapters; dependencies are injected at the application's composition root.

### 8.2 Deployment view

```mermaid
%% App_Web Blending - Deployment view
%% Version: 2.1 | Date: 2026-12-02 | Owner: Blending Supervisor
flowchart TB
    subgraph Users["Users - plant WiFi / mobile data / office"]
        P["Phone - Supervisor<br/>capture + camera"]
        D["Desktop - Production / Quality<br/>consult + print"]
    end
    subgraph Host["Server (self-hosted)"]
        subgraph Docker["Docker Compose"]
            C1["proxy<br/>Caddy/Traefik :443"]
            C2["app<br/>API + web UI"]
            C6["worker<br/>same codebase<br/>outbox jobs: PDFs, upload, mail"]
            C3["db<br/>PostgreSQL 18"]
            C4["n8n<br/>existing"]
            C5["backup<br/>nightly pg_dump + file mirror"]
        end
        V1[("volume: db data")]
        V2[("volume: backups<br/>DB dumps + mirror of batch files")]
    end
    subgraph MS["Microsoft"]
        G["Graph API<br/>dedicated Entra app<br/>PENDING IT authorization"]
        O[("OneDrive now<br/>SharePoint later")]
        E["EWS company mail<br/>no Exchange Online"]
    end
    P -- HTTPS --> C1
    D -- HTTPS --> C1
    C1 --> C2
    C2 --> C3
    C6 --> C3
    C6 -- "webhook" --> C4
    C6 -- "Graph upload" --> G
    C3 --- V1
    C5 --> C3
    C5 --- V2
    C2 -- "webhook (internal network)" --> C4
    C4 --> E
    C2 -- "OAuth2 client credentials" --> G
    G --> O
    C5 -. "encrypted DB copy" .-> O
    O -. "nightly file mirror" .-> C5
```

```mermaid
%% App_Web Blending - Deployment view
%% Version: 2.1 | Date: 2026-12-02 | Owner: Blending Supervisor
flowchart TB
    subgraph Users["Users - plant WiFi / mobile data / office"]
        P["Phone - Supervisor<br/>capture + camera"]
        D["Desktop - Production / Quality<br/>consult + print"]
    end
    subgraph Host["Server (self-hosted)"]
        subgraph Docker["Docker Compose"]
            C1["proxy<br/>Caddy/Traefik :443"]
            C2["app<br/>API + web UI"]
            C6["worker<br/>same codebase<br/>outbox jobs: PDFs, upload, mail"]
            C3["db<br/>PostgreSQL 18"]
            C4["n8n<br/>existing"]
            C5["backup<br/>nightly pg_dump + file mirror"]
        end
        V1[("volume: db data")]
        V2[("volume: backups<br/>DB dumps + mirror of batch files")]
    end
    subgraph MS["Microsoft"]
        G["Graph API<br/>dedicated Entra app<br/>PENDING IT authorization"]
        O[("OneDrive now<br/>SharePoint later")]
        E["EWS company mail<br/>no Exchange Online"]
    end
    P -- HTTPS --> C1
    D -- HTTPS --> C1
    C1 --> C2
    C2 --> C3
    C6 --> C3
    C6 -- "webhook" --> C4
    C6 -- "Graph upload" --> G
    C3 --- V1
    C5 --> C3
    C5 --- V2
    C2 -- "webhook (internal network)" --> C4
    C4 --> E
    C2 -- "OAuth2 client credentials" --> G
    G --> O
    C5 -. "encrypted DB copy" .-> O
    O -. "nightly file mirror" .-> C5
```

*Source: `docs/diagrams/10_deployment.mmd`*

### 8.3 Data model

#### Part A — formula catalog

```mermaid
%% App_Web Blending - Logical data model (part A - formula catalog)
%% Version: 2.2 | Date: 2026-11-17 | Owner: Blending Supervisor
erDiagram
    PRODUCT ||--|{ FORMULA_VERSION : "has versions"
    PRODUCT }o--|| LOSS_CATEGORY : "uses one"
    PRODUCT ||--o{ SPEC_VERSION : "may define"
    FORMULA_VERSION ||--|{ FORMULA_ALCOHOL : "contains (max 3)"
    FORMULA_VERSION ||--o{ FORMULA_INGREDIENT : "contains (all lines above water)"
    FORMULA_ALCOHOL }o--|| ALCOHOL_MATERIAL : "catalog item"
    FORMULA_INGREDIENT }o--o| SOLID_MATERIAL : "gal per UOM (LB items)"

    PRODUCT {
        uuid id PK
        string item_id UK "e.g. 666VODKA-750x6-80P"
        string name
        string code UK "consecutive prefix, e.g. PRODUCT-A"
        string customer
        string process "CASK | REGULAR | FORMULA"
        string filtration "NONE | CHILL | CARTUCHO_CHILL | PADS | CARTUCHO | BAG"
        string internal_spirit "RYE | BOURBON | VODKA | GIN ... (tasting form)"
        uuid loss_category_id FK
        int next_internal_number
        bool active
    }
    LOSS_CATEGORY {
        uuid id PK
        string name "Transfer | Chill | CF + Cartridge | PADs | Cartridge | Bag"
        decimal loss_pct "1.0 | 3.0 | 4.0 | 2.5 | 1.5 | 2.0"
        int version
    }
    SPEC_VERSION {
        uuid id PK
        uuid product_id FK
        int version
        string parameter "ABV | SG | DENSITY | PH | BRIX"
        decimal target
        decimal low
        decimal high
        bool is_acceptance_criterion
    }
    FORMULA_VERSION {
        uuid id PK
        uuid product_id FK
        int version
        int rev_no "Rev. No. of the template"
        date rev_date
        decimal target_proof
        string alcohol_method "TARGET_SHARE | FIXED_VOLUME (Product A only)"
        string water_mode "NONE | BALANCE | FIXED"
        string template "STANDARD_2026 | LEGACY"
        string status "ACTIVE | SUPERSEDED"
        string source_file
        string source_sha256
    }
    FORMULA_ALCOHOL {
        uuid id PK
        uuid formula_version_id FK
        uuid alcohol_material_id FK
        decimal formula_proof
        decimal usage_share "share of target PG, sum = 1"
    }
    FORMULA_INGREDIENT {
        uuid id PK
        uuid formula_version_id FK
        uuid solid_material_id FK "LB items only"
        string item_id
        string description
        string uom "GAL | LB"
        decimal use_per_wg "qty = use x W"
        decimal gal_per_uom "1 for GAL, catalog value for LB"
        bool is_water
        bool is_correction_diluent
    }
    ALCOHOL_MATERIAL {
        uuid id PK
        string code UK "e.g. GNS6x190-USGAL"
        string standard_name
        string type "GNS | Bourbon | Rye | Brandy ..."
        decimal nominal_proof
    }
    SOLID_MATERIAL {
        uuid id PK
        string code UK "e.g. RMXXXX-DEXTROSE"
        string description
        decimal gal_per_uom "sugar 0.0755, carbon 0"
    }
```

```mermaid
%% App_Web Blending - Logical data model (part A - formula catalog)
%% Version: 2.2 | Date: 2026-11-17 | Owner: Blending Supervisor
erDiagram
    PRODUCT ||--|{ FORMULA_VERSION : "has versions"
    PRODUCT }o--|| LOSS_CATEGORY : "uses one"
    PRODUCT ||--o{ SPEC_VERSION : "may define"
    FORMULA_VERSION ||--|{ FORMULA_ALCOHOL : "contains (max 3)"
    FORMULA_VERSION ||--o{ FORMULA_INGREDIENT : "contains (all lines above water)"
    FORMULA_ALCOHOL }o--|| ALCOHOL_MATERIAL : "catalog item"
    FORMULA_INGREDIENT }o--o| SOLID_MATERIAL : "gal per UOM (LB items)"

    PRODUCT {
        uuid id PK
        string item_id UK "e.g. 666VODKA-750x6-80P"
        string name
        string code UK "consecutive prefix, e.g. PRODUCT-A"
        string customer
        string process "CASK | REGULAR | FORMULA"
        string filtration "NONE | CHILL | CARTUCHO_CHILL | PADS | CARTUCHO | BAG"
        string internal_spirit "RYE | BOURBON | VODKA | GIN ... (tasting form)"
        uuid loss_category_id FK
        int next_internal_number
        bool active
    }
    LOSS_CATEGORY {
        uuid id PK
        string name "Transfer | Chill | CF + Cartridge | PADs | Cartridge | Bag"
        decimal loss_pct "1.0 | 3.0 | 4.0 | 2.5 | 1.5 | 2.0"
        int version
    }
    SPEC_VERSION {
        uuid id PK
        uuid product_id FK
        int version
        string parameter "ABV | SG | DENSITY | PH | BRIX"
        decimal target
        decimal low
        decimal high
        bool is_acceptance_criterion
    }
    FORMULA_VERSION {
        uuid id PK
        uuid product_id FK
        int version
        int rev_no "Rev. No. of the template"
        date rev_date
        decimal target_proof
        string alcohol_method "TARGET_SHARE | FIXED_VOLUME (Product A only)"
        string water_mode "NONE | BALANCE | FIXED"
        string template "STANDARD_2026 | LEGACY"
        string status "ACTIVE | SUPERSEDED"
        string source_file
        string source_sha256
    }
    FORMULA_ALCOHOL {
        uuid id PK
        uuid formula_version_id FK
        uuid alcohol_material_id FK
        decimal formula_proof
        decimal usage_share "share of target PG, sum = 1"
    }
    FORMULA_INGREDIENT {
        uuid id PK
        uuid formula_version_id FK
        uuid solid_material_id FK "LB items only"
        string item_id
        string description
        string uom "GAL | LB"
        decimal use_per_wg "qty = use x W"
        decimal gal_per_uom "1 for GAL, catalog value for LB"
        bool is_water
        bool is_correction_diluent
    }
    ALCOHOL_MATERIAL {
        uuid id PK
        string code UK "e.g. GNS6x190-USGAL"
        string standard_name
        string type "GNS | Bourbon | Rye | Brandy ..."
        decimal nominal_proof
    }
    SOLID_MATERIAL {
        uuid id PK
        string code UK "e.g. RMXXXX-DEXTROSE"
        string description
        decimal gal_per_uom "sugar 0.0755, carbon 0"
    }
```

*Source: `docs/diagrams/09a_er_formula_catalog.mmd`*

#### Part B — batch, revisions and signatures (PRODUCT and FORMULA_* boxes are detailed in Part A)

```mermaid
%% App_Web Blending - Logical data model (part B - batch, revisions and signatures)
%% Version: 2.5 | Date: 2026-11-17 | Owner: Blending Supervisor
erDiagram
    USER ||--o{ BATCH : creates
    USER ||--o| SIGNATURE : "has image"
    PRODUCT ||--o{ BATCH : produces
    FORMULA_VERSION ||--o{ BATCH : "is used by"
    BATCH ||--|{ BATCH_REVISION : "has revisions"
    BATCH_REVISION ||--o| SIGNATURE_ACT : "signed by"
    USER ||--o{ SIGNATURE_ACT : signs
    BATCH ||--o{ NOTIFICATION : triggers
    BATCH ||--o{ RELEASE_DECISION : "release history"
    BATCH_REVISION ||--o{ RELEASE_DECISION : "decisions apply to"
    USER ||--o{ RELEASE_DECISION : records
    USER ||--o{ AUDIT_LOG : "acts in"
    DISTRIBUTION_LIST ||--o{ NOTIFICATION : "sent to"
    BATCH_REVISION ||--o{ OUTBOX_JOB : "queues on close"

    USER {
        uuid id PK
        string email UK
        string full_name
        string initials
        string roles "ADMIN, SUPERVISOR, FORMULA_ADMIN, RELEASE_APPROVER, VIEWER (several allowed)"
        string pin_hash "all roles except VIEWER"
        bool active
    }
    SIGNATURE {
        uuid id PK
        uuid user_id FK
        string image_path
        datetime uploaded_at
    }
    BATCH {
        uuid id PK
        string internal_number UK "PRODUCT-A-0343"
        uuid product_id FK
        uuid formula_version_id FK
        string status "documentation status"
        string release_status "PENDING | AWAITING_ENDORSEMENT | APPROVED | REJECTED | SUSPENDED"
        datetime released_at
        string sizing_mode "TARGET_WG | BASE_INGREDIENT | BARREL_DILUTION"
        int current_revision
        int content_version "increases on any change to the product"
        decimal target_wg
        decimal target_proof
        decimal calculated_proof
        decimal measured_final_proof
        uuid final_measurement_id FK
        decimal expected_loss_pct
        string tank
        string ws_batch_number
        decimal ws_wine_gallons
        uuid created_by FK
        datetime created_at
        datetime signed_at
        datetime closed_at
        string folder_url
    }
    BATCH_REVISION {
        uuid id PK
        uuid batch_id FK
        int revision "0, 1, 2..."
        string reason "mandatory from revision 1"
        uuid formula_version_id FK "snapshot"
        uuid spec_version_id FK "snapshot"
        decimal loss_pct "snapshot"
        string template_versions "Batching Record, Log_Batch, Specs, tasting form"
        decimal abv_tolerance "snapshot, 0.3"
        string documents_status "PENDING | COMPLETE | FAILED"
        string engine_version
        json snapshot "canonical JSON (RFC 8785), complete signed data"
        string snapshot_sha256 "hash signed in SIGNATURE_ACT"
        datetime created_at
    }
    OUTBOX_JOB {
        uuid id PK
        uuid batch_revision_id FK
        string type "RENDER_PDFS | UPLOAD | NOTIFY | RELEASE_PDF"
        string idempotency_key UK "batch + revision + type"
        string status "PENDING | RUNNING | SENDING | DONE | FAILED | UNCERTAIN"
        int attempts
        datetime next_run_at
        datetime accepted_at "n8n accepted the email"
        string last_error
    }
    SIGNATURE_ACT {
        uuid id PK
        uuid batch_revision_id FK
        uuid signer_id FK
        datetime signed_at
        string confirmation_text
        string content_sha256
        bool pin_verified
    }
    NOTIFICATION {
        uuid id PK
        uuid batch_id FK
        string event "BATCH_CLOSED | OK_TO_PACK_REQUESTED | RELEASE_APPROVED | RELEASE_REJECTED"
        string status "SENT | FAILED"
        int attempts
        datetime sent_at
    }
    DISTRIBUTION_LIST {
        uuid id PK
        string name "Production | Quality"
        string emails
    }
    RELEASE_DECISION {
        uuid id PK
        uuid batch_id FK
        uuid batch_revision_id FK "revision it applies to"
        int content_version "batch content when recorded"
        string validity "VALID | STALE"
        string kind "MASTER_DISTILLER | MD_CARRY_OVER | SUPERVISOR_OK_TO_PACK | BOTTLING_ENDORSEMENT | SUSPENSION"
        string decision "APPROVED | REJECTED"
        uuid recorded_by FK
        datetime recorded_at
        bool pin_verified
        uuid evidence_attachment_id FK
        string note
    }
    AUDIT_LOG {
        uuid id PK
        uuid user_id FK
        datetime at
        string action
        string entity
        string entity_id
        string old_value
        string new_value
        string reason
    }
```

```mermaid
%% App_Web Blending - Logical data model (part B - batch, revisions and signatures)
%% Version: 2.5 | Date: 2026-11-17 | Owner: Blending Supervisor
erDiagram
    USER ||--o{ BATCH : creates
    USER ||--o| SIGNATURE : "has image"
    PRODUCT ||--o{ BATCH : produces
    FORMULA_VERSION ||--o{ BATCH : "is used by"
    BATCH ||--|{ BATCH_REVISION : "has revisions"
    BATCH_REVISION ||--o| SIGNATURE_ACT : "signed by"
    USER ||--o{ SIGNATURE_ACT : signs
    BATCH ||--o{ NOTIFICATION : triggers
    BATCH ||--o{ RELEASE_DECISION : "release history"
    BATCH_REVISION ||--o{ RELEASE_DECISION : "decisions apply to"
    USER ||--o{ RELEASE_DECISION : records
    USER ||--o{ AUDIT_LOG : "acts in"
    DISTRIBUTION_LIST ||--o{ NOTIFICATION : "sent to"
    BATCH_REVISION ||--o{ OUTBOX_JOB : "queues on close"

    USER {
        uuid id PK
        string email UK
        string full_name
        string initials
        string roles "ADMIN, SUPERVISOR, FORMULA_ADMIN, RELEASE_APPROVER, VIEWER (several allowed)"
        string pin_hash "all roles except VIEWER"
        bool active
    }
    SIGNATURE {
        uuid id PK
        uuid user_id FK
        string image_path
        datetime uploaded_at
    }
    BATCH {
        uuid id PK
        string internal_number UK "PRODUCT-A-0343"
        uuid product_id FK
        uuid formula_version_id FK
        string status "documentation status"
        string release_status "PENDING | AWAITING_ENDORSEMENT | APPROVED | REJECTED | SUSPENDED"
        datetime released_at
        string sizing_mode "TARGET_WG | BASE_INGREDIENT | BARREL_DILUTION"
        int current_revision
        int content_version "increases on any change to the product"
        decimal target_wg
        decimal target_proof
        decimal calculated_proof
        decimal measured_final_proof
        uuid final_measurement_id FK
        decimal expected_loss_pct
        string tank
        string ws_batch_number
        decimal ws_wine_gallons
        uuid created_by FK
        datetime created_at
        datetime signed_at
        datetime closed_at
        string folder_url
    }
    BATCH_REVISION {
        uuid id PK
        uuid batch_id FK
        int revision "0, 1, 2..."
        string reason "mandatory from revision 1"
        uuid formula_version_id FK "snapshot"
        uuid spec_version_id FK "snapshot"
        decimal loss_pct "snapshot"
        string template_versions "Batching Record, Log_Batch, Specs, tasting form"
        decimal abv_tolerance "snapshot, 0.3"
        string documents_status "PENDING | COMPLETE | FAILED"
        string engine_version
        json snapshot "canonical JSON (RFC 8785), complete signed data"
        string snapshot_sha256 "hash signed in SIGNATURE_ACT"
        datetime created_at
    }
    OUTBOX_JOB {
        uuid id PK
        uuid batch_revision_id FK
        string type "RENDER_PDFS | UPLOAD | NOTIFY | RELEASE_PDF"
        string idempotency_key UK "batch + revision + type"
        string status "PENDING | RUNNING | SENDING | DONE | FAILED | UNCERTAIN"
        int attempts
        datetime next_run_at
        datetime accepted_at "n8n accepted the email"
        string last_error
    }
    SIGNATURE_ACT {
        uuid id PK
        uuid batch_revision_id FK
        uuid signer_id FK
        datetime signed_at
        string confirmation_text
        string content_sha256
        bool pin_verified
    }
    NOTIFICATION {
        uuid id PK
        uuid batch_id FK
        string event "BATCH_CLOSED | OK_TO_PACK_REQUESTED | RELEASE_APPROVED | RELEASE_REJECTED"
        string status "SENT | FAILED"
        int attempts
        datetime sent_at
    }
    DISTRIBUTION_LIST {
        uuid id PK
        string name "Production | Quality"
        string emails
    }
    RELEASE_DECISION {
        uuid id PK
        uuid batch_id FK
        uuid batch_revision_id FK "revision it applies to"
        int content_version "batch content when recorded"
        string validity "VALID | STALE"
        string kind "MASTER_DISTILLER | MD_CARRY_OVER | SUPERVISOR_OK_TO_PACK | BOTTLING_ENDORSEMENT | SUSPENSION"
        string decision "APPROVED | REJECTED"
        uuid recorded_by FK
        datetime recorded_at
        bool pin_verified
        uuid evidence_attachment_id FK
        string note
    }
    AUDIT_LOG {
        uuid id PK
        uuid user_id FK
        datetime at
        string action
        string entity
        string entity_id
        string old_value
        string new_value
        string reason
    }
```

*Source: `docs/diagrams/09b_er_batches.mmd`*

#### Part C — additions, measurements and attachments

```mermaid
%% App_Web Blending - Logical data model (part C - additions, measurements and attachments)
%% Version: 2.5 | Date: 2026-11-17 | Owner: Blending Supervisor
erDiagram
    BATCH ||--|{ BATCH_ALCOHOL : plans
    BATCH ||--o{ BATCH_LINE : plans
    BATCH ||--o{ ADDITION_EVENT : records
    ADDITION_EVENT }o--o| BATCH_ALCOHOL : "adds alcohol"
    ADDITION_EVENT }o--o| BATCH_LINE : "adds ingredient"
    BATCH_ALCOHOL }o--|| FORMULA_ALCOHOL : "line of"
    BATCH_LINE }o--|| FORMULA_INGREDIENT : "line of"
    BATCH ||--o{ MEASUREMENT : has
    BATCH ||--o{ ATTACHMENT : has
    MEASUREMENT ||--o| ATTACHMENT : "evidenced by"

    BATCH_ALCOHOL {
        uuid id PK
        uuid batch_id FK
        uuid formula_alcohol_id FK
        decimal actual_proof
        decimal calc_proof_gallons
        decimal calc_wine_gallons
        decimal actual_wine_gallons "sum of events"
    }
    BATCH_LINE {
        uuid id PK
        uuid batch_id FK
        uuid formula_ingredient_id FK
        decimal calc_qty
        decimal actual_qty "sum of events"
        string unit
    }
    ADDITION_EVENT {
        uuid id PK
        uuid batch_id FK
        string ingredient "alcohol, line or correction diluent"
        decimal qty
        string unit
        decimal actual_proof "alcohols only"
        bool is_corrective
        datetime added_at
        uuid user_id FK
        string note "optional"
    }
    MEASUREMENT {
        uuid id PK
        uuid batch_id FK
        string kind "DENSITY_SG | ABV_PROOF | ABV_FULL | BRIX | PH"
        string value_source "PHOTO_VERIFIED | MANUAL_PHOTO_ILLEGIBLE | ASSISTED"
        string manual_note
        decimal abv_pct
        decimal proof
        decimal density_g_cm3
        decimal specific_gravity
        decimal brix
        decimal ph
        decimal temp_f
        datetime measured_at
        uuid attachment_id FK
        string spec_status "IN | OUT | NO_SPEC"
        string status "ACCEPTED | REJECTED | INVALIDATED"
        uuid recorded_by FK
        string corrective_action
    }
    ATTACHMENT {
        uuid id PK
        uuid batch_id FK
        string kind "PHOTO | TASTING_FORM | TASTING_FORM_SIGNED | PDF | OTHER"
        bool added_after_close
        uuid uploaded_by FK
        string file_name "BATCH_type_yyyymmdd-hhmmss_uuid8.ext"
        string storage_item_id "Graph drive item id"
        string storage_url
        string sha256
        int size_bytes
        string mime_type
        int version "1, 2... (e.g. TastingForm_v2)"
        datetime uploaded_at
    }
```

```mermaid
%% App_Web Blending - Logical data model (part C - additions, measurements and attachments)
%% Version: 2.5 | Date: 2026-11-17 | Owner: Blending Supervisor
erDiagram
    BATCH ||--|{ BATCH_ALCOHOL : plans
    BATCH ||--o{ BATCH_LINE : plans
    BATCH ||--o{ ADDITION_EVENT : records
    ADDITION_EVENT }o--o| BATCH_ALCOHOL : "adds alcohol"
    ADDITION_EVENT }o--o| BATCH_LINE : "adds ingredient"
    BATCH_ALCOHOL }o--|| FORMULA_ALCOHOL : "line of"
    BATCH_LINE }o--|| FORMULA_INGREDIENT : "line of"
    BATCH ||--o{ MEASUREMENT : has
    BATCH ||--o{ ATTACHMENT : has
    MEASUREMENT ||--o| ATTACHMENT : "evidenced by"

    BATCH_ALCOHOL {
        uuid id PK
        uuid batch_id FK
        uuid formula_alcohol_id FK
        decimal actual_proof
        decimal calc_proof_gallons
        decimal calc_wine_gallons
        decimal actual_wine_gallons "sum of events"
    }
    BATCH_LINE {
        uuid id PK
        uuid batch_id FK
        uuid formula_ingredient_id FK
        decimal calc_qty
        decimal actual_qty "sum of events"
        string unit
    }
    ADDITION_EVENT {
        uuid id PK
        uuid batch_id FK
        string ingredient "alcohol, line or correction diluent"
        decimal qty
        string unit
        decimal actual_proof "alcohols only"
        bool is_corrective
        datetime added_at
        uuid user_id FK
        string note "optional"
    }
    MEASUREMENT {
        uuid id PK
        uuid batch_id FK
        string kind "DENSITY_SG | ABV_PROOF | ABV_FULL | BRIX | PH"
        string value_source "PHOTO_VERIFIED | MANUAL_PHOTO_ILLEGIBLE | ASSISTED"
        string manual_note
        decimal abv_pct
        decimal proof
        decimal density_g_cm3
        decimal specific_gravity
        decimal brix
        decimal ph
        decimal temp_f
        datetime measured_at
        uuid attachment_id FK
        string spec_status "IN | OUT | NO_SPEC"
        string status "ACCEPTED | REJECTED | INVALIDATED"
        uuid recorded_by FK
        string corrective_action
    }
    ATTACHMENT {
        uuid id PK
        uuid batch_id FK
        string kind "PHOTO | TASTING_FORM | TASTING_FORM_SIGNED | PDF | OTHER"
        bool added_after_close
        uuid uploaded_by FK
        string file_name "BATCH_type_yyyymmdd-hhmmss_uuid8.ext"
        string storage_item_id "Graph drive item id"
        string storage_url
        string sha256
        int size_bytes
        string mime_type
        int version "1, 2... (e.g. TastingForm_v2)"
        datetime uploaded_at
    }
```

*Source: `docs/diagrams/09c_er_additions_measurements.mmd`*

### 8.4 Key sequences

#### Login (magic link)

```mermaid
%% App_Web Blending - Sequence: passwordless login (magic link)
%% Version: 1.5 | Date: 2026-11-11 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Web / PWA
    participant AUTH as Auth Service
    participant DB as PostgreSQL
    participant NOTI as Notification Service
    participant MAIL as n8n + EWS

    U->>UI: Enter company email
    UI->>AUTH: POST /auth/request-link
    AUTH->>DB: Is email an active registered user?
    alt Registered and not rate-limited
        AUTH->>DB: Store SHA-256 hash of single-use token, expires in 15 min
        AUTH->>NOTI: Send sign-in email
        NOTI->>MAIL: Webhook with recipient + link
        MAIL-->>U: Email with sign-in link
    else Unknown email or rate-limited
        AUTH->>AUTH: Do nothing, log attempt
    end
    AUTH-->>UI: Same neutral message in both cases
    U->>UI: Open link
    UI-->>U: Landing page with "Sign in" button (GET does not consume token)
    U->>UI: Click "Sign in"
    UI->>AUTH: POST /auth/verify (token)
    AUTH->>DB: Validate hash, not used, not expired
    alt Valid
        AUTH->>DB: Mark token used, create session
        AUTH-->>UI: Secure HttpOnly session cookie
        UI-->>U: Home screen by role
    else Invalid / expired
        AUTH-->>UI: Error, offer new link
    end
    opt SUPERVISOR / FORMULA_ADMIN after 1 h of inactivity
        UI-->>U: Screen locked, enter PIN
        U->>UI: PIN
        UI->>AUTH: POST /auth/unlock (PIN)
        AUTH-->>UI: Unlocked (5 wrong attempts: session closed, new link required)
    end
```

```mermaid
%% App_Web Blending - Sequence: passwordless login (magic link)
%% Version: 1.6 | Date: 2026-11-20 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Web / PWA
    participant AUTH as Auth Service
    participant DB as PostgreSQL
    participant NOTI as Notification Service
    participant MAIL as n8n + EWS

    U->>UI: Enter company email
    UI->>AUTH: POST /auth/request-link
    AUTH->>DB: Is email an active registered user?
    alt Registered and not rate-limited
        AUTH->>DB: Store SHA-256 hash of single-use token, expires in 15 min
        AUTH->>NOTI: Send sign-in email
        NOTI->>MAIL: Webhook with recipient + link
        MAIL-->>U: Email with sign-in link
    else Unknown email or rate-limited
        AUTH->>AUTH: Do nothing, log attempt
    end
    AUTH-->>UI: Same neutral message in both cases
    U->>UI: Open link
    UI-->>U: Landing page with "Sign in" button (GET does not consume token)
    U->>UI: Click "Sign in"
    UI->>AUTH: POST /auth/verify (token)
    AUTH->>DB: Validate hash, not used, not expired
    alt Valid
        AUTH->>DB: Mark token used, create session
        AUTH-->>UI: Secure HttpOnly session cookie
        UI-->>U: Home screen by role
    else Invalid / expired
        AUTH-->>UI: Error, offer new link
    end
    opt ADMIN / SUPERVISOR / FORMULA_ADMIN / RELEASE_APPROVER after 1 h of inactivity
        UI-->>U: Screen locked, enter PIN
        U->>UI: PIN
        UI->>AUTH: POST /auth/unlock (PIN)
        AUTH-->>UI: Unlocked (5 wrong attempts: session closed, new link required)
    end
```

*Source: `docs/diagrams/04_seq_login_magic_link.mmd`*

#### Formula preview

```mermaid
%% App_Web Blending - Sequence: formula preview (informational simulation)
%% Version: 2.0 | Date: 2026-11-17 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Mobile PWA
    participant FORM as Formula Service
    participant CALC as Calculation Engine
    participant DB as PostgreSQL

    S->>UI: Search product
    UI->>FORM: GET /formulas?search=
    FORM->>DB: Query active formulas
    DB-->>FORM: Matches
    FORM-->>UI: Product list
    S->>UI: Select product, sizing mode and value
    S->>UI: Enter actual proof per alcohol (optional, defaults to formula proof)
    UI->>CALC: POST /calculate (formula version, inputs)
    CALC->>CALC: PG per alcohol fixed, WG = PG / (actual proof / 100)
    CALC->>CALC: Non-alcoholic qty = use x batch WG (LB items to gal with catalog factor)
    CALC->>CALC: Water = W - alcohols WG - non-alcoholic gal
    CALC->>CALC: Preview only: split water 98 % now + 2 % reserved for proof adjustment
    CALC-->>UI: Quantities, totals, expected loss
    UI-->>S: Preview marked "PRELIMINARY - NOT A BATCH RECORD"
    Note over UI,DB: Nothing is stored. No batch number is consumed.
    opt Supervisor decides to proceed
        S->>UI: "Create batch from this preview"
        Note over UI: Continues in sequence 06
    end
```

```mermaid
%% App_Web Blending - Sequence: formula preview (informational simulation)
%% Version: 2.0 | Date: 2026-11-17 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Mobile PWA
    participant FORM as Formula Service
    participant CALC as Calculation Engine
    participant DB as PostgreSQL

    S->>UI: Search product
    UI->>FORM: GET /formulas?search=
    FORM->>DB: Query active formulas
    DB-->>FORM: Matches
    FORM-->>UI: Product list
    S->>UI: Select product, sizing mode and value
    S->>UI: Enter actual proof per alcohol (optional, defaults to formula proof)
    UI->>CALC: POST /calculate (formula version, inputs)
    CALC->>CALC: PG per alcohol fixed, WG = PG / (actual proof / 100)
    CALC->>CALC: Non-alcoholic qty = use x batch WG (LB items to gal with catalog factor)
    CALC->>CALC: Water = W - alcohols WG - non-alcoholic gal
    CALC->>CALC: Preview only: split water 98 % now + 2 % reserved for proof adjustment
    CALC-->>UI: Quantities, totals, expected loss
    UI-->>S: Preview marked "PRELIMINARY - NOT A BATCH RECORD"
    Note over UI,DB: Nothing is stored. No batch number is consumed.
    opt Supervisor decides to proceed
        S->>UI: "Create batch from this preview"
        Note over UI: Continues in sequence 06
    end
```

*Source: `docs/diagrams/05_seq_formula_preview.mmd`*

#### Create batch and record additions

```mermaid
%% App_Web Blending - Sequence: create batch and record additions
%% Version: 1.0 | Date: 2026-11-09 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Web / PWA
    participant BATCH as Batch Service
    participant CALC as Calculation Engine
    participant DB as PostgreSQL

    S->>UI: New batch (product, sizing input, actual proofs, tank)
    UI->>BATCH: POST /batches
    BATCH->>CALC: Calculate with formula version in force
    CALC-->>BATCH: Theoretical quantities
    BATCH->>DB: BEGIN transaction
    BATCH->>DB: Lock product row, read next internal number
    BATCH->>DB: Insert batch PRODUCT-A-0343, status DRAFT, link formula version
    BATCH->>DB: Increment product counter
    BATCH->>DB: COMMIT
    BATCH-->>UI: Batch created with number and calculated sheet
    loop Each addition event (several per ingredient, may take several days)
        S->>UI: Ingredient, quantity, proof (alcohols), optional note
        UI->>BATCH: POST /batches/{id}/addition-events
        BATCH->>BATCH: Corrective allowed only for formula alcohols, water or product diluent
        BATCH->>DB: Save event, status IN_PROGRESS
        opt An ABV reading was already approved
            BATCH->>DB: Mark event corrective, reading INVALIDATED
        end
        BATCH-->>UI: Show deviation vs theoretical
    end
    S->>UI: Enter the inventory system data (INV batch #, WG, tank)
    UI->>BATCH: PATCH /batches/{id}/whiskey-systems
    BATCH->>DB: Save
    BATCH-->>UI: Checklist of pending items for closing
```

```mermaid
%% App_Web Blending - Sequence: create batch and record additions
%% Version: 1.0 | Date: 2026-11-09 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Web / PWA
    participant BATCH as Batch Service
    participant CALC as Calculation Engine
    participant DB as PostgreSQL

    S->>UI: New batch (product, sizing input, actual proofs, tank)
    UI->>BATCH: POST /batches
    BATCH->>CALC: Calculate with formula version in force
    CALC-->>BATCH: Theoretical quantities
    BATCH->>DB: BEGIN transaction
    BATCH->>DB: Lock product row, read next internal number
    BATCH->>DB: Insert batch PRODUCT-A-0343, status DRAFT, link formula version
    BATCH->>DB: Increment product counter
    BATCH->>DB: COMMIT
    BATCH-->>UI: Batch created with number and calculated sheet
    loop Each addition event (several per ingredient, may take several days)
        S->>UI: Ingredient, quantity, proof (alcohols), optional note
        UI->>BATCH: POST /batches/{id}/addition-events
        BATCH->>BATCH: Corrective allowed only for formula alcohols, water or product diluent
        BATCH->>DB: Save event, status IN_PROGRESS
        opt An ABV reading was already approved
            BATCH->>DB: Mark event corrective, reading INVALIDATED
        end
        BATCH-->>UI: Show deviation vs theoretical
    end
    S->>UI: Enter the inventory system data (INV batch #, WG, tank)
    UI->>BATCH: PATCH /batches/{id}/whiskey-systems
    BATCH->>DB: Save
    BATCH-->>UI: Checklist of pending items for closing
```

*Source: `docs/diagrams/06_seq_create_batch.mmd`*

#### Measurements, signature, documents and notification

```mermaid
%% App_Web Blending - Sequence: measurements, signature, documents and notification
%% Version: 2.0 | Date: 2026-11-17 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Mobile PWA
    participant MEAS as Measurement Service
    participant BATCH as Batch Service
    participant DB as PostgreSQL (outbox)
    participant WK as Worker
    participant DOC as Document Generator
    participant STO as Storage Adapter
    participant OD as OneDrive (Graph)
    participant NOTI as Notification Service
    participant MAIL as n8n + EWS
    actor PQ as Production + Quality

    UI-->>S: Step label "Reading 1 of 2 - DENSITY & SG" + values to read
    S->>UI: Take photo of density meter / alcohol analyzer screen
    alt Photo legible
        S->>UI: Type or verify only the values of this reading
        UI->>UI: Consistency checks (no ABV in DENSITY & SG, proof = 2 x ABV)
    else Photo illegible
        S->>UI: Mark illegible, type values + short note
        Note over UI: Photo is saved anyway, source MANUAL - PHOTO ILLEGIBLE
    end
    UI->>MEAS: POST /batches/{id}/measurements (kind, values, source, photo)
    MEAS->>STO: Upload photo
    STO->>OD: PUT Productos/Product A/PRODUCT-A-0343/images/...
    OD-->>STO: File id + URL
    MEAS->>MEAS: Compare with product specs if they exist
    alt ABV reading outside target ABV ± 0.3
        MEAS-->>UI: BLOCKING alert (measured, target, accepted range)
        Note over MEAS: Reading + photo stored as REJECTED (history only, never in PDFs)
        S->>UI: Correct batch (record addition if any), then new ABV reading: new photo or manual correction
    else ABV within tolerance or non-ABV reading
        MEAS-->>UI: Saved, in-app out-of-spec badge if applicable
    end
    Note over S,MEAS: Repeat for "Reading 2 of 2 - ABV & PROOF" and optional Brix / pH
    opt Signed tasting form already available (see sequence 11)
        S->>UI: Photo or scan of signed form
        UI->>MEAS: POST attachment (kind = TASTING_FORM_SIGNED)
    end
    S->>UI: Sign and close: confirmation + PIN
    UI->>BATCH: POST /batches/{id}/close
    BATCH->>BATCH: Verify PIN, validate mandatory items
    alt Something missing
        BATCH-->>UI: 422 list of missing items, batch stays open
    else Complete
        BATCH->>DB: One transaction: freeze revision + snapshot, signature act (SHA-256), status CLOSED, outbox jobs
        BATCH-->>UI: Closed. Documents in progress
        WK->>DB: Take next job (idempotency key = batch + revision + type)
        WK->>DOC: Render Batching Record, Log_Batch, Specs, Complete PDF
        WK->>STO: Upload 4 PDFs (overwrite if retried)
        STO->>OD: PUT files in batch folder
        OD-->>STO: Item id
        WK->>DB: Store item id, SHA-256 and size, job DONE
        WK->>NOTI: Notify job (only after PDFs are DONE)
        NOTI->>MAIL: Summary + link to batch page
        MAIL-->>PQ: Email notification
        WK->>DB: Job DONE, or retry with backoff (max 3), then FAILED + alert
        UI-->>S: Documents complete, links to PDFs and folder
    end
```

```mermaid
%% App_Web Blending - Sequence: measurements, signature, documents and notification
%% Version: 2.0 | Date: 2026-11-17 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Mobile PWA
    participant MEAS as Measurement Service
    participant BATCH as Batch Service
    participant DB as PostgreSQL (outbox)
    participant WK as Worker
    participant DOC as Document Generator
    participant STO as Storage Adapter
    participant OD as OneDrive (Graph)
    participant NOTI as Notification Service
    participant MAIL as n8n + EWS
    actor PQ as Production + Quality

    UI-->>S: Step label "Reading 1 of 2 - DENSITY & SG" + values to read
    S->>UI: Take photo of density meter / alcohol analyzer screen
    alt Photo legible
        S->>UI: Type or verify only the values of this reading
        UI->>UI: Consistency checks (no ABV in DENSITY & SG, proof = 2 x ABV)
    else Photo illegible
        S->>UI: Mark illegible, type values + short note
        Note over UI: Photo is saved anyway, source MANUAL - PHOTO ILLEGIBLE
    end
    UI->>MEAS: POST /batches/{id}/measurements (kind, values, source, photo)
    MEAS->>STO: Upload photo
    STO->>OD: PUT Productos/Product A/PRODUCT-A-0343/images/...
    OD-->>STO: File id + URL
    MEAS->>MEAS: Compare with product specs if they exist
    alt ABV reading outside target ABV ± 0.3
        MEAS-->>UI: BLOCKING alert (measured, target, accepted range)
        Note over MEAS: Reading + photo stored as REJECTED (history only, never in PDFs)
        S->>UI: Correct batch (record addition if any), then new ABV reading: new photo or manual correction
    else ABV within tolerance or non-ABV reading
        MEAS-->>UI: Saved, in-app out-of-spec badge if applicable
    end
    Note over S,MEAS: Repeat for "Reading 2 of 2 - ABV & PROOF" and optional Brix / pH
    opt Signed tasting form already available (see sequence 11)
        S->>UI: Photo or scan of signed form
        UI->>MEAS: POST attachment (kind = TASTING_FORM_SIGNED)
    end
    S->>UI: Sign and close: confirmation + PIN
    UI->>BATCH: POST /batches/{id}/close
    BATCH->>BATCH: Verify PIN, validate mandatory items
    alt Something missing
        BATCH-->>UI: 422 list of missing items, batch stays open
    else Complete
        BATCH->>DB: One transaction: freeze revision + snapshot, signature act (SHA-256), status CLOSED, outbox jobs
        BATCH-->>UI: Closed. Documents in progress
        WK->>DB: Take next job (idempotency key = batch + revision + type)
        WK->>DOC: Render Batching Record, Log_Batch, Specs, Complete PDF
        WK->>STO: Upload 4 PDFs (overwrite if retried)
        STO->>OD: PUT files in batch folder
        OD-->>STO: Item id
        WK->>DB: Store item id, SHA-256 and size, job DONE
        WK->>NOTI: Notify job (only after PDFs are DONE)
        NOTI->>MAIL: Summary + link to batch page
        MAIL-->>PQ: Email notification
        WK->>DB: Job DONE, or retry with backoff (max 3), then FAILED + alert
        UI-->>S: Documents complete, links to PDFs and folder
    end
```

*Source: `docs/diagrams/07_seq_measurements_close.mmd`*

#### Master Distiller tasting form and attachments after closing

```mermaid
%% App_Web Blending - Sequence: Master Distiller tasting form and attachments after closing
%% Version: 2.5 | Date: 2026-11-17 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Web / PWA
    participant BATCH as Batch Service
    participant DOC as Document Generator
    participant STO as Storage Adapter
    participant OD as OneDrive (Graph)
    actor MD as Master Distiller

    S->>UI: "Generate tasting form" on batch page (status IN_PROGRESS or later)
    UI->>BATCH: POST /batches/{id}/tasting-form
    BATCH->>DOC: Fill template: product, date, alcohol type, tank, WG, target proof, PG, batch #, INV #, DMA reading, QR
    DOC->>STO: Upload PRODUCT-A-0343_TastingForm.pdf (if it exists: new version _v2, _v3..., never overwritten)
    STO->>OD: PUT batch folder
    DOC-->>UI: PDF ready to print
    S->>MD: Hand over printed form with sample
    MD-->>S: Signed form (sensory analysis, score, Approved By)
    S->>UI: Record decision + PIN (note mandatory if Rejected)
    UI->>BATCH: Store decision with current content version
    Note over BATCH: Any later change to the product makes it STALE (FR-REL-02 AC3)
    alt Batch still open
        S->>UI: Scan QR or open batch, attach photo / PDF
        UI->>BATCH: POST attachment (kind = TASTING_FORM_SIGNED)
        Note over BATCH: Included in Complete PDF at closing
    else Batch already CLOSED
        S->>UI: Scan QR or open batch, "Attach file"
        UI->>BATCH: POST /batches/{id}/attachments
        BATCH->>BATCH: Status stays CLOSED, no PDF regeneration, no email
        BATCH->>STO: Upload to attachments/PRODUCT-A-0343_TASTING-FORM_20261110-143012_9f2c1a7b.pdf
        STO->>OD: PUT file
        BATCH-->>UI: File listed on batch page (type, user, date)
    end
```

```mermaid
%% App_Web Blending - Sequence: Master Distiller tasting form and attachments after closing
%% Version: 2.5 | Date: 2026-11-17 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Web / PWA
    participant BATCH as Batch Service
    participant DOC as Document Generator
    participant STO as Storage Adapter
    participant OD as OneDrive (Graph)
    actor MD as Master Distiller

    S->>UI: "Generate tasting form" on batch page (status IN_PROGRESS or later)
    UI->>BATCH: POST /batches/{id}/tasting-form
    BATCH->>DOC: Fill template: product, date, alcohol type, tank, WG, target proof, PG, batch #, INV #, DMA reading, QR
    DOC->>STO: Upload PRODUCT-A-0343_TastingForm.pdf (if it exists: new version _v2, _v3..., never overwritten)
    STO->>OD: PUT batch folder
    DOC-->>UI: PDF ready to print
    S->>MD: Hand over printed form with sample
    MD-->>S: Signed form (sensory analysis, score, Approved By)
    S->>UI: Record decision + PIN (note mandatory if Rejected)
    UI->>BATCH: Store decision with current content version
    Note over BATCH: Any later change to the product makes it STALE (FR-REL-02 AC3)
    alt Batch still open
        S->>UI: Scan QR or open batch, attach photo / PDF
        UI->>BATCH: POST attachment (kind = TASTING_FORM_SIGNED)
        Note over BATCH: Included in Complete PDF at closing
    else Batch already CLOSED
        S->>UI: Scan QR or open batch, "Attach file"
        UI->>BATCH: POST /batches/{id}/attachments
        BATCH->>BATCH: Status stays CLOSED, no PDF regeneration, no email
        BATCH->>STO: Upload to attachments/PRODUCT-A-0343_TASTING-FORM_20261110-143012_9f2c1a7b.pdf
        STO->>OD: PUT file
        BATCH-->>UI: File listed on batch page (type, user, date)
    end
```

*Source: `docs/diagrams/11_seq_tasting_form_attachments.mmd`*

#### Release: Master Distiller decision and OK to pack

```mermaid
%% App_Web Blending - Sequence: release (Master Distiller decision and OK to pack)
%% Version: 2.3 | Date: 2026-11-11 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Web / PWA
    participant REL as Release Service
    participant AUD as Audit Log
    participant DOC as Document Generator
    participant STO as Storage Adapter
    participant NOTI as Notification Service
    actor BM as Bottling Manager
    actor PQ as Production + Quality

    S->>UI: Record Master Distiller decision + signed form + PIN
    UI->>REL: POST /batches/{id}/release/master-distiller
    REL->>AUD: Log decision (user, time, value, batch revision)
    alt Decision Rejected
        REL->>REL: Release REJECTED (applied when documentation is CLOSED)
        REL->>NOTI: Release rejected event
        NOTI-->>PQ: Email with reason and link
    else Decision Approved
        S->>UI: Approve OK to pack + PIN (documentation CLOSED, documents COMPLETE)
        UI->>REL: POST /batches/{id}/release/approve
        REL->>AUD: Log approval
        REL->>NOTI: OK to pack requested
        NOTI-->>BM: Email with link to batch
        BM->>UI: Give endorsement + PIN
        UI->>REL: POST /batches/{id}/release/endorse
        REL->>REL: Check endorser differs from approver
        REL->>AUD: Log endorsement
        REL->>REL: Release APPROVED
        REL->>DOC: Render BATCH_Release.pdf
        DOC->>STO: Upload to batch folder (closed documents untouched)
        REL->>NOTI: Release approved event
        NOTI-->>PQ: Email: OK to pack
    end
```

```mermaid
%% App_Web Blending - Sequence: release (Master Distiller decision and OK to pack)
%% Version: 2.3 | Date: 2026-11-11 | Owner: Blending Supervisor
sequenceDiagram
    autonumber
    actor S as Blending Supervisor
    participant UI as Web / PWA
    participant REL as Release Service
    participant AUD as Audit Log
    participant DOC as Document Generator
    participant STO as Storage Adapter
    participant NOTI as Notification Service
    actor BM as Bottling Manager
    actor PQ as Production + Quality

    S->>UI: Record Master Distiller decision + signed form + PIN
    UI->>REL: POST /batches/{id}/release/master-distiller
    REL->>AUD: Log decision (user, time, value, batch revision)
    alt Decision Rejected
        REL->>REL: Release REJECTED (applied when documentation is CLOSED)
        REL->>NOTI: Release rejected event
        NOTI-->>PQ: Email with reason and link
    else Decision Approved
        S->>UI: Approve OK to pack + PIN (documentation CLOSED, documents COMPLETE)
        UI->>REL: POST /batches/{id}/release/approve
        REL->>AUD: Log approval
        REL->>NOTI: OK to pack requested
        NOTI-->>BM: Email with link to batch
        BM->>UI: Give endorsement + PIN
        UI->>REL: POST /batches/{id}/release/endorse
        REL->>REL: Check endorser differs from approver
        REL->>AUD: Log endorsement
        REL->>REL: Release APPROVED
        REL->>DOC: Render BATCH_Release.pdf
        DOC->>STO: Upload to batch folder (closed documents untouched)
        REL->>NOTI: Release approved event
        NOTI-->>PQ: Email: OK to pack
    end
```

*Source: `docs/diagrams/13_seq_release.mmd`*

### 8.5 Integration readiness (future)

- **Storage adapter** interface (`put`, `get`, `link`, `mkdir`) means that moving from OneDrive to SharePoint only changes the adapter.
- **REST API** with OpenAPI documentation allows other tools (warehouse, BI) to consume batches, formulas and reports.
- **Events** (`batch.created`, `batch.closed`) published by webhook let n8n or other tools react without code changes.
- **Assisted reading hook** lets the existing Telegram + vision automation propose measurement values from photos in Phase 3 (FR-MEAS-06).

---

## 9. Alternatives considered (pros / cons)

### 9.1 Platform

| Option | Pros | Cons | Decision |
|---|---|---|---|
| **A. Custom web app (FastAPI + PostgreSQL + PWA) on server** | Full control of calculations and PDF layout; no licenses; reuses server, n8n and Graph; scalable and integrable | Development and maintenance effort; depends on one self-hosted server | **Recommended** |
| B. Microsoft Power Apps + SharePoint lists | Native Microsoft login; low code | Requires licenses and a Microsoft 365 tenant; weak for exact PDF layouts and complex math | Rejected |
| C. n8n + web forms only | Very fast to prototype; already in place | Poor UX for multi-day batches; hard to version business logic; limited reporting | Rejected as main app; n8n kept for email |
| D. Improved Excel with macros | Familiar; no hosting | Does not solve mobile, notifications, consecutive control or lost documents | Rejected |

### 9.2 Authentication

| Option | Pros | Cons | Decision |
|---|---|---|---|
| **Magic link to company email** | No passwords to manage; uses the existing company identity; simple for 7 users | Security depends on the mailbox; email delays block login; link scanners | **Selected**, with the mitigations in FR-AUTH-01 |
| Email + password | Works if email is down | Password resets, storage and policy to manage | Fallback only if magic link fails in the pilot |
| Microsoft SSO (Entra ID) | Strongest; central control | Needs an administrator to register the app | Future option |

### 9.3 Storage

| Option | Pros | Cons | Decision |
|---|---|---|---|
| **OneDrive now, SharePoint later via adapter** | Available today; users already use it; easy migration | Personal OneDrive is tied to one employee | **Selected** (risk R-04) |
| Files only on server | Simple | Users cannot browse the folders; single point of failure | Rejected |

### 9.4 Document generation

| Option | Pros | Cons | Decision |
|---|---|---|---|
| **HTML templates to PDF** | Faithful layout reproduction of OP-004; versionable templates; fast | Templates must be built to match | **Selected** |
| Fill the Excel template, then convert to PDF | Reuses the existing files | Needs LibreOffice on the server; fragile formulas and external links (`[1]SupportStaff`) | Rejected |

---

## 10. Impact and risks

**Impact.** Positive: −70 % documentation time, zero paper and toner for batch records, immediate access for Production and Quality, controlled numbering and data ready for reporting. Organizational: the Supervisor's work changes from typing to validating, and Production and Quality consult online instead of receiving paper.

| ID | Risk | Probability | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | Calculation error reaches production | Low | High | §5 golden tests; 2–4 weeks of parallel run against Excel; theoretical-vs-actual alerts | Supervisor |
| R-02 | Formula import misreads cells (structure varies) | Medium | High | Standard template from the formula cleanup in progress; label-based parser for older files; per-file report; manual validation of the sample and of each formula on first use | Formula Admin |
| R-03 | Generated Log_Batch is not accepted by Quality | Medium | High | Exact template; Quality sign-off before go-live (FR-DOC-03 AC1) | Quality |
| R-04 | Records live in a personal OneDrive (person leaves or the account is disabled) | Medium | High | Request SharePoint now; storage adapter; nightly backups | Supervisor / Management |
| R-05 | A compromised mailbox gives access to the app | Low | Medium | Allowlist of users, short single-use tokens, rate limits, session revoke, login logs | Developer |
| R-06 | EWS or n8n outage delays login links and notifications | Medium | Medium | Retries, failure visibility, resend button; password fallback option | Developer |
| R-07 | server failure | Low | High | Cross backup (NFR-07): DB copy in OneDrive, files in OneDrive; documented restore (RTO 4 h) | Developer |
| R-08 | Hosting requires approval from the owning organization | Low | High | Obtain the hosting approval before deployment; the application does not modify existing IT systems | Maintainer |
| R-09 | Single key user (bus factor) | High | Medium | User guide; second FORMULA_ADMIN trained; documentation in the repository | Supervisor |
| R-10 | Typing on the phone in the plant (gloves, wet hands) | Medium | Low | Large inputs, numeric keypad, photo-first flow | Developer |
| R-11 | Scope creep (inventory, OCR, approvals) | Medium | Medium | Non-objectives (§2.3); Phase 4 backlog; changes go through this document | Supervisor |
| R-12 | IT authorization of the Entra app is delayed, so the app cannot write to OneDrive | Medium | High | Request it at the start of Phase 0; keep it separate from the existing app; temporary server storage for development only | Supervisor |
| R-13 | A retry sends a duplicate email when the result of a send is uncertain | Low | Low | Idempotency key checked by n8n; reference in the subject; "result uncertain" status (FR-DOC-07) | Developer |

---

## 11. Implementation plan by phases

Each phase ends with its exit criteria met and a short demo. There is no fixed date; the duration estimates assume part-time development.

The estimates cover development only. The parallel run (2–4 weeks) and the Quality validation are scheduled separately and are **not** included in them.

| Phase | Scope | Exit criteria | Estimate |
|---|---|---|---|
| **0 — Foundations** | Git repo, virtual environment, CI, Docker Compose on server, domain + HTTPS, magic-link login, roles, request IT authorization of the dedicated Entra app (pending), Graph connection to OneDrive, n8n EWS webhook test, backups, audit log base (FR-AUD-01) | FR-AUTH-01/02/03, FR-AUD-01 (users and roles), FR-STOR-02, NFR-04/05 and the database part of NFR-07 pass; Entra app authorized; a test email is received and a test file is written to OneDrive | 2–3 weeks |
| **1 — Formula catalog and preview** | Formula model and versioning, bulk Excel import with report, loss category list, specs, calculation engine, preview on mobile | 100 % of the active formula files (~180) imported or reported; §5 golden tests green; preview used by the Supervisor for 1 week | 3–4 weeks |
| **2 — Batch MVP** | Create batch, consecutive with seeding, additions, INV data, guided measurements + photos with manual fallback, signature, 4 PDFs, pre-filled tasting form, folder storage, closing checklist, attachments after closing, release (Master Distiller decision, OK to pack with Bottling Manager endorsement), batch, signature and release events in the audit log, basic batch search (FR-REP-01), controlled reopen with revisions (FR-BATCH-08), notification, mobile PWA | Quality sign-off of the Log_Batch; M-9 met; **parallel run of 2–4 weeks (≥ 15 batches) with no discrepancy**; file snapshots and full restore of DB + files (NFR-07) tested; then paper is stopped | 6–7 weeks |
| **3 — Consultation and reports** | Reports (period/product, losses, consumption), CSV/PDF export, case-to-WG helper, assisted reading of instrument photos (FR-MEAS-06, reusing the existing Telegram + vision automation) | Production and Quality use reports without help | 2–3 weeks |
| **4 — Improvements (backlog)** | SharePoint migration (when SharePoint is available; includes the migration script of FR-STOR-02 AC2); mail through Microsoft Graph when Exchange Online is contracted; specs and blocking alerts for all products; barrel-level registry; raw-material lots / warehouse integration; the inventory system Excel import; digital tasting form filled in by the Master Distiller from a phone or PC (replaces the printed form); production processes and procedures in the same app, with quality traceability and production records | Each item is approved and prioritized separately | — |

### 11.1 Test plan

| Level | What is tested | When | Pass criterion |
|---|---|---|---|
| Unit | Calculation engine (rules C-1 to C-13, §5 reference cases), status changes, permissions per role | Every commit (CI) | 100 % pass; engine coverage ≥ 90 % |
| Import | All active formula files and the product master | Phase 1, and every time the files change | 100 % imported or reported; 20-formula sample matches Excel ±0.01 |
| Integration | Graph upload to a test folder, n8n EWS webhook, PDF rendering | Phase 0 and before each release | Files and test email received |
| End-to-end | Create → additions → measurements → sign → close → release, on a phone | Before each release | Script completed without errors |
| Security | Role matrix (403 for VIEWER), rate limits, CSRF, expired and reused links | Before go-live | No finding open |
| Recovery | Worker stopped during a closing (FR-DOC-07 AC1); full restore of DB + files (NFR-07) | Before go-live, then quarterly | Documents complete; a retry does not send a second email (n8n key check); restore within RTO 4 h |
| Acceptance | Supervisor validates reference cases; Quality signs off the Log_Batch; parallel run | Phase 1 and 2 | Sign-offs recorded |

---

## 12. Success metrics

Baselines are measured during Phase 1 by timing 10 real batches with the current process.

| ID | Metric | Baseline | Target | How it is measured |
|---|---|---|---|---|
| M-1 | Documentation time per batch (whole process) | ~15 min of active work (no waiting) | **≤ 4.5 min (−70 %)** | Stopwatch on 10 batches before and after, plus active time recorded by the app |
| M-2 | Paper pages printed for batch records (tasting form excluded, A-6) | ~2 copies × pages + reprints | **0** | Count after paper stop |
| M-3 | Manual calculations | Every batch | **0** | 100 % of batches calculated by the app |
| M-4 | Reprints or corrections caused by typos | Recurring | **0 reprints**; corrections before closing | Count of reopened batches per month |
| M-5 | Batches with missing photos or documents | Recurring | **0 %** | Closing checklist enforcement |
| M-6 | Numbering errors (duplicates or gaps not justified) | Not controlled | **0** | Monthly consecutive report |
| M-7 | Batches notified to Production and Quality | Paper delivery | **100 % within 5 min** | Notification log |
| M-8 | Batches captured from phone | 0 | ≥ 80 % of measurements captured on mobile | Device stored per action |
| M-9 | Traceability lookup time | ~10 min | **< 1 min** | Timed test of 10 random batches |
| M-10 | Adoption | — | 100 % of batches in the app for 4 consecutive weeks after paper stop | Batch count vs the inventory system |
| M-11 | Lost documents | Recurring | **0** | Every closed batch has its folder and 4 PDFs (automatic check) |
| M-12 | Batches closed with ABV out of tolerance (±0.3) | Not controlled | **0** | Monthly check of the final ABV of every closed batch |
| M-13 | Rejected ABV readings per 100 batches | Measured during Phase 2 | Downward trend | Monthly count of REJECTED readings (trend indicator, not a pass/fail target) |

---

## 13. Assumptions and open questions

**Assumptions (to be validated in design):**
- A-1: *(Resolved in v1.4)* The target proof always prevails. The alcohol percentages of the formula only set the share of each alcohol (C-3).
- A-2: The expected loss is informational for reports and does not increase the quantities to blend (C-7).
- A-3: *(Replaced in v1.8)* OK to pack is no longer a checkbox of the Batching Record: it is the release approval of FR-REL-03. Closing only requires confirming that filtration is complete.
- A-4: The product code used in the consecutive is the product name in uppercase with hyphens (Product A → `PRODUCT-A`), editable by FORMULA_ADMIN.
- A-5: The alcohol type printed on the tasting form is the Internal Spirit of the formula (cell B4) for every product; FORMULA_ADMIN can edit it. The product name goes in the notes of the Log_Batch.
- A-6: "Zero paper" covers the batch records only. The tasting form is still printed and signed by hand by the Master Distiller until the digital form of the Phase 4 backlog exists.

**Open questions:**
- Q-1: *(Resolved in v1.5)* The split by usage share was validated with the Product B formula.
- Q-2: *(Resolved in v1.5)* Water rule in C-10 and barrel dilution in C-11.
- Q-6: *(Resolved in v1.6)* Product A keeps its formula as written (FIXED_VOLUME, C-3). It is the only product with this method.
- Q-7: *(Closed in v2.0)* The cleaned Product B file on the standard template no longer has the 0.05694 factor, so no formula uses an uplift (C-5).
- Q-8: *(Resolved in v1.6)* The Log_Batch Total PG uses the target proof.
- Q-9: *(Resolved in v1.10)* No. Sheet names vary, so the importer finds the formula sheet by its content (FR-FORM-01).
- Q-10: *(Resolved in v1.9)* Yes: OK to pack requires a Master Distiller decision of Approved.
- Q-11: *(Resolved in v1.9)* Bottling Manager: one named person (the Release Approver).
- Q-12: *(Resolved in v1.9)* Formula Administrators: two named people (Formula Admin 1 and Formula Admin 2).
- Q-13: *(Resolved in v1.9)* Yes: separate `{BATCH}_Release.pdf`.
- Q-14: *(Resolved in v1.10, refined in v2.5)* If two files exist for the same product, the most recent one prevails. "Most recent" is the highest revision declared in the file (Rev. No., then Rev. date), and FORMULA_ADMIN confirms the activation (FR-FORM-01 AC5).
- Q-15: *(Resolved in v2.0)* Loss categories: PADs 2.5 %, Cartridge 1.5 %, Bag 2 % (1 % + 1 % standard transfer). Alcohol type: Internal Spirit, taken from the formula.
- Q-16: *(Resolved in v2.1)* (a) Product A stays as a legacy file until the Supervisor validates a migration. (b) CASK: the target proof is the proof of the barrel dump (C-11). (c) Product F Item ID corrected by the Supervisor. (d) Internal Spirit for every product; the product name goes in the Log_Batch notes.
- Q-17: *(Resolved in v2.4)* Yes: Quality and the person responsible for the inventory system entries accept that the Log_Batch *Total PG* uses the target proof and *Final Proof* the measured proof (FR-DOC-03 AC2).
- Q-18: *(Resolved in v2.4)* Yes: the tasting is repeated when additions, quantities or measurements change; for documentary corrections only, the Supervisor carries the previous decision with the PIN and a note (FR-REL-05 AC3).
- Q-19: *(Resolved in v2.8)* The temperature column is removed from the Batching Record. The measured temperature is in the DMA readings.
- Q-20: *(Resolved in v2.8)* The Batching Record shows one row per ingredient, not one line per event (FR-DOC-02 AC2).
- Q-3: *(Resolved in v2.9)* Records are kept indefinitely until further notice (FR-STOR-03).
- Q-4: *(Resolved in v1.10)* Hosting approval is required before deployment (R-08).
- Q-5: *(Resolved in v1.11)* Product master received: `Lista_Productos_BOMs.xlsx` (FR-FORM-05).

---

## 14. Approvals

| Role | Name | Signature | Date |
|---|---|---|---|
| Blending Supervisor (owner) | | | |
| Quality (Log_Batch format) | | | |
| Production | | | |
| Bottling Manager | Release Approver | | |
| IT (Entra app authorization) | | | |
| Management | | | |
