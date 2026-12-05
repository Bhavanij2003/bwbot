# SOP review notes (4 December 2026)

All 71 SOP PDFs from `SOP.zip` were read, renamed `SOP-001` to `SOP-071`, sorted, and listed in `knowledge/sop_index.csv`. The CSV keeps each SOP's own Doc ID (`bw_doc_id`) and original path (`original_file`), so you can trace every file back.

| Folder | Count | What the bot does with it |
| --- | --- | --- |
| `customer/` | 12 | May use the rules directly in answers |
| `background/` | 21 | May summarise "what happens next" in one plain sentence |
| `internal/` | 38 | Never read |

## Customer (12)
Hot Desking, Meeting Rooms, Dedicated Desk, Private Office, Event Space, Community and Etiquette, Visitor Management, Courier and Parcels, Lost and Found, Food and Meals, Parking, Printing and Scanning.

These describe rules members follow or see: booking, check-in, guests, parcels, lost items, meals, parking, printing and etiquette.

## Background (21)
Service Requests and Tickets, Complaint Management, Member Experience, Member Onboarding, Member Offboarding, Deposits and Refunds, Collections and Late Payment, Reception / Front Desk, IT Support, Facility Management, Asset Management, Fire and Life Safety, Health and Safety, Pantry Beverages, Drinking Water, and six housekeeping SOPs members ask about (workstation, washroom, meeting room and pantry cleaning, waste segregation, infection control).

These explain staff work after a member asks for something. They contain SLA targets, penalties and approval steps, which the bot must not promise or read out. The system prompt enforces this.

## Internal (38)
- **Money and sales:** Billing and Invoicing, Petty Cash, Pricing and Discounts, Quotation and Proposal, Sales and Leads, Site Visit Sales Tour (all contain discount authority, negotiation guidance or bank details).
- **Security and safety command:** Access Control, Emergency Response, Incident Management, Security Management, VIP Management, Information Security, Internet and Network, Risk Management, Business Continuity.
- **Staff and company running:** HR (4), Procurement (2), Quality and Process (7), Management (2), Communication Management, Inventory and Stores, Legal Contracts, and five specialist housekeeping SOPs (chemicals, deep cleaning, spills, glass, sweeping).

What customers need from these topics (tour flow, quote flow, lost access card, emergencies) is already in the core knowledge base, in safe customer wording.

## Issues found in the SOPs (please fix at source)

| # | Issue | Where | Action |
| --- | --- | --- | --- |
| 1 | **Bank account number and IFSC** appear in the text | SOP-034 Billing and Invoicing | Remove them, then you can move this SOP to `background/` |
| 2 | Many values are blank `[ATZ]` placeholders (e.g. 112 in Meeting Rooms, 105 in Pricing) | Most SOPs | The bot is told never to fill these in. Fill them in the SOPs, or confirm them in `overrides.md` |
| 3 | **Hot desk no-show:** SOP says a 60-minute window (08:30–09:30); the booking system releases the desk after 30 minutes | SOP-001 | Bot follows the system. Confirm in `overrides.md` #21 |
| 4 | **Meeting room cancellation** has tiers by room type in the SOP (blank values); the system has one window | SOP-002 | Bot follows the system. Confirm in `overrides.md` #22 |
| 5 | **Different support emails:** helpdesk@binaryworks.in, support@binaryworks.com, billing@binaryworks.com, print@binaryworks.in; the website uses support@b-w.ai | SOP-012, 014, 021, 034 | Bot gives only support@b-w.ai. Confirm in `overrides.md` #23 |
| 6 | **Virtual office** clients mentioned, but no such plan on the website | SOP-016, 017 | Confirm in `overrides.md` #24 |
| 7 | Building called **RMZ Millennia** in one SOP vs **Millenia Business Park - II** on the website | SOP-045 VIP | Confirm in `overrides.md` #25 |
| 8 | **Duplicate Doc IDs:** BW-SOP-VM-001 used by both Visitor Management and Vendor Management; BW-SOP-QMS-047 by both Document Control and Quality Management | SOP-007/055, SOP-066/069 | Renumber in your document register |
| 9 | Every SOP is marked "Internal — Controlled Operational Document" | All | Make sure management is fine with customer-facing and background SOPs being used (as summaries) by a public bot |
| 10 | Event Space SOP has an event Wi-Fi SSID and passcode field (currently blank) | SOP-005 | Never fill it in a copy given to the bot; the bot never shares Wi-Fi credentials |
