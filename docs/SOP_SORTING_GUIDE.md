# How to sort your 71 SOP PDFs

Every SOP goes into exactly ONE of three folders under `knowledge/sops/`, and gets ONE row in `knowledge/sop_index.csv`. This decides what the bot is allowed to know.

## The three folders

| Folder | `audience` value in the CSV | The bot may... | Put here when the SOP... |
| --- | --- | --- | --- |
| `customer/` | `customer` | Use the content directly in answers | Describes rules or steps that customers follow or see (how to book, what's allowed, timings, fees) |
| `background/` | `background` | Summarise in one plain sentence ("our team verifies it, then...") but never read out the steps | Describes what staff do after a customer acts (approvals, verification, processing, timelines) |
| `internal/` | `internal` | Nothing. This folder is never read. | Is about security, money handling, HR, staff, vendors, systems, emergencies, or anything confidential |

## Quick test for each SOP

Ask these three questions in order. Stop at the first "yes".

1. **Would it be a problem if a customer read this SOP in full?** (It has staff names, phone numbers, passwords, bank details, security methods, internal approvals or cash handling.) → `internal/`
2. **Does the customer do or see these steps themselves?** → `customer/`
3. **Does it only explain what staff do after the customer asks for something?** → `background/`

**If you are unsure, choose `internal/`.** It is always safer to leave something out.

## Typical examples for a workspace like BW

| SOP topic | Folder |
| --- | --- |
| Visitor registration and pass rules | customer |
| Meeting room booking and cancellation | customer |
| Hot desk booking and check-in | customer |
| Study Hub rules for students | customer |
| Pantry and meal booking | customer |
| Event registration and attendance | customer |
| Parcel and courier collection | customer |
| House rules, noise, cleanliness | customer |
| Parking rules for members | customer |
| Helpdesk ticket raising and response | customer |
| Tenant onboarding and activation | background |
| Quotation preparation and approval | background |
| Security deposit verification | background |
| Monthly invoice generation | background |
| Refund processing | background |
| Exit and deposit settlement | background |
| Student ID verification | background |
| Access card issue and deactivation | background |
| CCTV review, security patrols | internal |
| Cash handling, petty cash | internal |
| Staff shifts, HR, payroll, hiring | internal |
| Vendor and contractor management | internal |
| Fire and emergency command roles | internal (the bot only says: go to reception / call 112) |
| Admin system, data backups, IT access | internal |

## Before you put a PDF in `customer/` or `background/`

- [ ] Remove or black out staff personal phone numbers and emails (keep only general ones like support@b-w.ai).
- [ ] Remove passwords, Wi-Fi keys, door codes, bank account numbers.
- [ ] Check the SOP is the latest version, and write its date in `last_updated` (YYYY-MM-DD).
- [ ] Make sure the PDF has selectable text (try selecting a sentence). Scanned images still work, but are less accurate.
- [ ] Make sure the PDF is not password-protected.

## File naming

`SOP-<3-digit number>_<Short_Title_With_Underscores>.pdf`

Good: `SOP-007_Hot_Desk_Booking.pdf`
Bad: `Hot desk SOP (final) v2 NEW.pdf`

## Filling `sop_index.csv`

One row per PDF, including the internal ones (so you can see all 71 in one place). Open it in Excel or Google Sheets and save it back as CSV (comma separated, UTF-8).

| Column | What to write | Example |
| --- | --- | --- |
| `file` | Exact file name, including `.pdf` | `SOP-007_Hot_Desk_Booking.pdf` |
| `sop_id` | The SOP number | `SOP-007` |
| `title` | Readable title | `Hot Desk Booking` |
| `audience` | `customer`, `background` or `internal` (must match the folder) | `customer` |
| `department` | Owning team | `Community` |
| `version` | Version number | `1.3` |
| `last_updated` | Date of this version, YYYY-MM-DD | `2026-11-02` |
| `owner` | Role (not a personal name if possible) | `Community Manager` |
| `notes` | Anything the bot should know | `Superseded by SOP-031 for students` |

See `knowledge/sop_index_EXAMPLE.csv` for filled example rows. Do not put the example rows into the real `sop_index.csv`.

## When two SOPs, or an SOP and the knowledge base, disagree

1. Ask the owner which is right.
2. Write the agreed answer in `knowledge/overrides.md`. Overrides always win.
3. Update or retire the outdated SOP (move it out of the folder and delete its CSV row).
