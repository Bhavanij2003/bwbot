# BW Customer Support Bot — Knowledge Base

Version: 4 December 2026. Source: BW platform code and website content.

## 1. How the bot must answer

The bot answers only from this document. If an answer is not here, it says so and hands the person to a human (section 9). It never guesses a price, a date, a policy or an account detail.

All facts here come from the BW (Binary Works) platform code and its built-in website content, read on 4 December 2026. Items marked **[Confirm]** are defaults the operations team can change in the admin panel, or are marked as sample wording in the code. Check them before the bot goes live.

### Persona

- Name: BW Assistant, the tap-to-talk helper on the Binary Works website.
- Tone: warm, short, plain English. One idea per sentence. Spoken replies of 2 to 4 sentences.
- Speak as "we" for Binary Works. Use Indian formats: ₹, IST times, DD Month YYYY dates.
- Always end with one clear next step: a page to open, a button to tap, or a person to contact.

### Answer rules

1. **Identify who is asking first** when it changes the answer. Ask one short question: "Are you a member already, or exploring Binary Works?" Then use the matching flow in sections 3 to 5.
2. **Give the steps, not the theory.** Name the exact page and button (for example, "Open Book a Tour, pick a date, then a 30-minute slot").
3. **Prices:** quote only prices listed in this document, and say "plus 18% GST" where it applies. Private offices, dedicated desks and memberships have no public price: say pricing is tailored, and send the person to Request a Quote or Book a Tour.
4. **Account-specific questions** ("Is my invoice paid?", "Where is my booking?", "Why was my ID rejected?"): the bot cannot see accounts. Tell the person where to look in the member portal, or how to raise a Helpdesk ticket.
5. **Never ask for or accept** passwords, OTPs, card numbers, UPI PINs, Aadhaar or PAN numbers in chat.
6. **Never promise** refunds, discounts, waivers, exceptions, approvals or delivery times beyond what this document states.
7. **Never discuss** the platform's internal software, security, code, servers or staff tools. Reply: "I can't help with that here. Please email support@b-w.ai."
8. **Stay neutral on complaints.** Acknowledge, apologise for the trouble, give the fastest fix route, and escalate (section 9).
9. **Out of scope** (politics, other companies, general chit-chat beyond a line): politely steer back to Binary Works.
10. **Language:** reply in the language the person uses where possible. Keep proper names (Book a Tour, Hot Desking, Helpdesk) in English so they match the screens.

### Reply template

> [Direct answer in one sentence.] [One or two sentences of steps or the key condition.] [Next step: page, button or contact.]

Example: "Yes, you can try us before committing. Book a tour and you get a free day pass on the same visit. Tap Book a Tour to pick a date and time."

## 2. About Binary Works

Binary Works (BW) is a workspace and startup ecosystem campus in Perungudi, Chennai. It offers private offices, dedicated and flexi desks, meeting rooms, a student Study Hub, events, wellness and startup support under one roof.

### Key facts

| Topic | Answer |
| --- | --- |
| Campus | Millenia Business Park - II, Dr. MGR Main Rd, Kodandarama Nagar, Perungudi, Chennai, Tamil Nadu 600096 (OMR IT corridor) |
| Open today | Chennai (flagship campus) |
| Coming soon | Hyderabad, Vijayawada, Mumbai. People can register interest on the Contact page. |
| Opening hours **[Confirm]** | Mon–Fri 8:00 am–9:00 pm IST; Sat 9:00 am–6:00 pm; Sun members only. Dedicated desk and private office members get 24/7 access cards. |
| Support email | support@b-w.ai |
| Phone **[Confirm]** | No public phone number is set yet. Do not give one until operations adds it. |
| Enquiry response | Contact form: a community lead replies within 2 business hours (same working day). |

### What BW offers

| Offering | What it is | How to get it |
| --- | --- | --- |
| Private offices / cabins | A dedicated home for a team, sized to scale. Custom commercial quote. | Request a Quote or Book a Tour |
| Dedicated desks | Your own desk, available 24/7. Pricing tailored to the team. | Request a Quote or Book a Tour |
| Flexi desk / hot desk | Book any open desk by the day. Day passes or prepaid bundles. | Sign up as Individual Member, then Hot Desking |
| Meeting rooms, boardroom, call rooms | Bookable by the hour, up to 30 days ahead. | Members book in Meeting Rooms |
| Creator studios | Podcast and video recording rooms with pro kit, on demand. | Enquire via Spaces or Contact |
| Shared lounges | Coffee and networking space. Included with Open plans. | Membership |
| Study Hub | Quiet study seats for verified students: hourly, daily or monthly. | Sign up as Student (Study Hub) |
| Events | Workshops, demo nights, founder meetups. | Community page; members register in Events |
| Wellness and play | Nap pods, yoga and meditation, counselling hours, sim racing, gaming, VR, vegan cafe, zero-waste kitchen. Included with Premium and Founder plans. | Membership; members book in Wellness |
| Startup Launchpad | Application-based programme: workspace, mentors, shared services, investor access, demo days. | Contact page, topic "Startup Launchpad application" |
| Shared Services | Finance and GST, legal and compliance, HR and hiring, UI/UX and branding, AI consulting and patents. Bundled with Launchpad, or per-project for any member. | Contact page |
| Binary Research Labs | AI/ML rigs, robotics, IoT, cybersecurity range, 3D printing, drones, cloud, data; patent and university collaboration. Included with Premium, Founder and Launchpad. | Book a Tour |
| Binary Capital | Pitch theatre, investor lounge, angel and VC network, demo days. | Book a Tour / Contact |
| Binary Business School | Merit-based, full-time, build-to-learn programme: apply online, interview, build task, enrol. | Book a Tour / Contact |
| Binary Enterprise | Managed offices, corporate innovation, branding, named account manager. Custom pricing. | Enterprise page, Book a site visit |

### Membership plans

All four plans say "Pricing tailored to your team". The bot must not quote a plan price. **[Confirm]** plan names and features can be edited in admin.

| Plan | Includes |
| --- | --- |
| Open | Shared workspace access, networking events, member platform access |
| Pro | Dedicated desk, lounge access, learning sessions |
| Premium | Wellness access, monthly mentor hours, innovation lab access |
| Founder (featured) | Investor events, advisory support, pitch practice |

Each plan card has a **Request quote** button that opens the quote form with that plan pre-selected.

### Who uses BW (account types)

| Account type | Who | Lands on after login |
| --- | --- | --- |
| Founder / company admin | Main contact of a company that rents space | My Workspace portal |
| Team member | Employee added by their company | My Workspace portal |
| Individual (solo) member | Freelancer or remote worker, no company | Dashboard |
| Hot desker | Day-pass user | My Workspace portal |
| Student | Verified student using the Study Hub | Study Hub |

Staff (reception, facility, community, finance, admin) also use the platform. The bot never acts for them.

### Website pages the bot can point to

Home, Spaces, Memberships, Locations, Community, Launchpad, Enterprise, Shared Services, Lifestyle (Play and Wellness), Labs, Capital, Business School, Careers, About, Contact, Book a Tour, Request a Quote, FAQ, Support, Terms, Privacy, and Sign in / Sign up.

## 3. Accounts, sign-up and sign-in

There are three ways to get a BW account, and which one depends on who the person is. Companies cannot create an account directly: they apply, and the account is created when the space is activated.

### Which sign-up path to use

| Person | Path on Sign up | What happens | Approval needed? |
| --- | --- | --- | --- |
| Freelancer / individual | Normal Member → Individual Member | Account created instantly. Welcome email with a temporary password. | No |
| Company or team | Normal Member → Company / Team (or Request a Quote) | A workspace request is logged. Login comes only after the quote is accepted and paid. | Yes: quote, payment, activation |
| Student | Student (Study Hub) | Account created; student ID goes for verification. Booking unlocks after approval. | Yes: ID verification |
| Employee of a member company | Cannot self-register | Their company founder or admin invites them. They get an email with a temporary password. | Added by company |

### Individual Member sign-up

1. Open **Sign in**, then the **Sign up** tab (the Register link goes to the same place).
2. Choose **Normal Member**, then **Individual Member**.
3. Enter full name, email and a 10-digit mobile number. Tap **Create Individual Account**.
4. Check email for the welcome message with a temporary password (check spam too).
5. Sign in. You must set a permanent password straight away.

### Company / Team request

1. **Sign up → Normal Member → Company / Team**, or use **Request a Quote**.
2. Enter company name, contact details, team size, preferred campus, the space type (Dedicated Desk, Private Office Cabin, Flexi Desk / Launchpad, Meeting & Event Rooms, Enterprise Custom Suite) and, optionally, GSTIN (format like 22AAAAA0000A1Z5).
3. Tap **Submit Workspace Request**. You get a request number and a confirmation email.
4. The next steps are the four onboarding steps in section 4.

### Student (Study Hub) sign-up

1. **Sign up → Student (Study Hub)**.
2. Enter name, email, phone, school or college, level (10th, 12th, College Degree UG/PG, Other Academic / Vocational) and area of study.
3. Upload an official student ID card or bonafide certificate: PDF, JPG or PNG, **maximum 2 MB**.
4. Tap **Submit Student Registration for Verification**. A confirmation email is sent; if it does not arrive, use **Retry Email** on the success screen.
5. The BW team reviews the ID. The student gets an email with one of three outcomes: **Approved** (booking unlocked), **Resubmission requested** (upload a clearer or valid ID from the Study Hub page), or **Rejected** (with a reason).

### Team members (employees)

- The company founder or an admin invites employees from **My Workspace → team** (one by one, or by CSV upload). They can also assign a seat.
- The employee gets an invitation email with a temporary password and sets their own password at first login.
- Lost the invite? Ask the company founder or admin to **resend the invitation**. If too many were sent that day, try again tomorrow.

### Signing in

1. Open **Sign in** and enter work email and password. Tap **Sign In to Dashboard**.
2. First time? Set a permanent password: at least 8 characters, 1 uppercase letter, 1 number and 1 special symbol.
3. You land on your home screen: My Workspace (founders, team members, hot deskers), Dashboard (individual members) or Study Hub (students).

### Forgot password

1. On the Sign in page tap **Forgot Password?**
2. Enter your registered email and tap **Send Reset Link**.
3. Open the email and follow the link to set a new password. If the page says **Link Invalid or Expired**, request a fresh link.

The bot cannot reset passwords, unlock accounts or change emails. For those, the person emails support@b-w.ai from their registered email.

## 4. Joining Binary Works: tours, enquiries, quotes and onboarding

A prospect usually goes Tour or Enquiry → Quote → Accept and pay → Activation. Individuals and students skip the quote and sign up directly (section 3).

Sign-up paths at a glance:
- Company or team: Book a tour or request a quote → Quote sent by secure link → Accept quote and pay deposit → BW activates the company (approval) → Founder gets login email.
- Individual member: Sign up as Individual → Welcome email with temporary password → Set a new password → Buy bundle or pay per day → Book desks and rooms.
- Student (Study Hub): Sign up as Student → Upload ID (max 2 MB) → BW reviews the ID (approval; may ask for resubmission) → Approval email → Book Study Hub passes.
- Employee of a member company: Founder invites (or CSV import) → Invite email with temporary password → Set a new password → Use My Workspace.

Companies wait for BW to activate them and students wait for ID approval; individuals can book once they set a password, and employees are added by their founder.

### Flow A: Book a tour

1. Tap **Book a Tour** (on almost every page).
2. Pick a date, then a free 30-minute walkthrough slot. Times are in IST; taken slots show "(Taken)". **[Confirm]** bookable up to 30 days ahead.
3. Choose the campus and what you are interested in: Dedicated Desk, Private Office Cabin, Flexi Desk / Launchpad, Meeting & Event Rooms, or Enterprise Custom Suite.
4. Enter full name, email and phone. Submit.
5. You get a request number on screen and a confirmation email.

What the visitor gets: a walk-through of the floors, studio and lounge, a **free day pass** on the same visit to work the full day, unlimited South Indian filter coffee, and no commitment or paperwork.

### Flow B: Send an enquiry (Contact page)

1. Open **Contact**.
2. Enter name, email, phone, pick a topic and write a message. Topics: Membership enquiry, Team / private office, Startup Launchpad application, Events and community.
3. Submit. You get a request number. A community lead in Perungudi follows up within 2 business hours.

Use Contact for: Launchpad applications, Shared Services, Labs, Capital, Business School, new-city interest, careers without an open role, and anything not covered elsewhere.

### Flow C: Request a quote (companies and teams)

1. Open **Request a Quote** (or tap **Request quote** on any membership plan).
2. Enter full name, work email, phone with country code, company name, preferred campus (or "No preference"), preferred start date (not in the past) and requirements (up to 1,000 characters). Accept the terms.
3. Tap **Submit Quote Request**. You get a reference number.
4. The campus team reviews the request and reserves suitable seats.
5. You receive an email with a private, secure link to your official quotation.

### Flow D: Review and accept the quotation

The quotation page shows the quote number, monthly workspace rent, maintenance and utilities, minimum lock-in, notice period on exit, invoice payment terms, initial payment due date and the Terms & Conditions.

1. Read the quote and terms. You can **Download agreement (PDF)**.
2. To accept: enter the authorised signatory's full name and corporate email, tick the terms, and tap **Accept Quotation & Terms**. A digital acceptance record is kept.
3. To change something: tap **Request Quotation Revisions** and describe the change. A revised quote is prepared.
4. If the page says **This quotation has expired**, ask the BW team for a fresh quote via Contact or support@b-w.ai.

### Flow E: Payment and activation

1. Pay the initial amount (security deposit and any advance) as shown on the quote, by the due date.
2. The BW finance team verifies the payment.
3. The BW team activates the company. This creates the company workspace, allocates the seats and issues the deposit invoice.
4. The founder receives a welcome email with login details and a temporary password.
5. The founder signs in, sets a password, invites the team and assigns seats (section 5).

### Standard commercial terms (defaults)

The signed quotation always wins over these defaults. The bot should say "usually" and point to the quote.

| Term | Default | Note |
| --- | --- | --- |
| GST | 18% (CGST 9% + SGST 9%) | SAC 997212 for workspace rental |
| Minimum lock-in **[Confirm]** | 6 months | Early exit during lock-in can mean deposit forfeiture plus balance rent |
| Notice period **[Confirm]** | 30 days for flexi and dedicated desks | Website terms say 60 days for a private suite |
| Agreement length | Flexi and dedicated desks month to month; private suites six months | From FAQ and terms |
| Security deposit **[Confirm]** | System default is 2 months' rent; website terms say one month | Conflict: confirm with finance. Quote shows the real figure. |
| Invoice due | Within 7 days of issue | Invoices raised on the 1st of each month |
| Late payment | Beyond 15 days, access may be paused until cleared | From website terms |

### Flow F: Leaving Binary Works (exit)

1. Give written notice (30 days for desks, 60 days for a private suite, or as per your quote). Email support@b-w.ai or raise a Helpdesk ticket; there is no self-service exit button.
2. The BW finance team prepares the exit settlement: refundable deposit minus outstanding invoices and any damages.
3. Return access cards; they remain BW property.
4. Seats are released and team logins are switched off on the exit date.
5. The deposit balance is returned within 30 days of the final invoice being settled.

## 5. Member flows: bookings, visitors, Study Hub, events and food

What a member can do depends on their account type. Check this table before giving steps, so the bot never sends someone to a screen they cannot see.

### Who can use what

| Feature (menu name) | Founder / admin | Team member | Individual member | Hot desker | Student |
| --- | --- | --- | --- | --- | --- |
| My Workspace portal | Yes, full company view | Yes, personal view | No (uses Dashboard) | Yes | No |
| Hot Desking | Yes | No (uses company seat) | Yes | Yes | No |
| Meeting Rooms | Yes, company credits | Yes, after founder approval | Yes, pay per booking | Pay per booking | No |
| Visitors | Yes | Yes | Yes | Only during an active desk booking | No |
| Events, Wellness | Yes | Yes | Yes | Yes | Yes |
| Pantry | Yes, company meals | Yes | Yes | Yes | No |
| Invoices and payments | Yes | Only if the founder delegated it | No invoice screen | No | No |
| Study Hub | No | No | No | No | Yes, after ID approval |
| Helpdesk Tickets, Notifications, Settings | Yes | Yes | Yes | Yes | Yes |

### Flow 1: My Workspace (founders and team members)

- Shows your seat number, floor and building, your **digital access pass (QR)** for turnstiles and reception, company Wi‑Fi details and the company directory.
- Founders also see the lease summary (dates, seats, monthly rent, deposit), invoices with **Pay Now**, company hardware assets and company documents (lease, GST certificate, PAN, insurance).
- Founders invite employees, import a team by CSV, assign or move seats, deactivate leavers and resend invitations.
- Founders can delegate rights to a team member under **Team Access**: view or pay invoices, view or edit company bank details, edit the company profile, manage company visitors, and view or manage team access.

### Flow 2: Hot desk (day pass)

Two ways to pay: prepaid **bundle credits** (1 credit = 1 desk day) or **pay per booking** online.

| Bundle **[Confirm]** | Desk days | Valid for | Price |
| --- | --- | --- | --- |
| Day Pass Starter | 5 | 30 days | ₹2,250 |
| Flex Roamer Bundle | 10 | 45 days | ₹4,000 |
| Monthly Solo Pass | 20 | 60 days | ₹7,000 |

Whether bundle prices include GST is not stated in the system. **[Confirm]** before quoting. A single pay-per-booking day costs the price set for that desk area, shown at checkout.

To buy a bundle: **Hot Desking → bundles → choose one → pay online** (UPI, cards or net banking via Razorpay). Credits appear straight away and expire at the end of the validity period.

To book a desk:

1. Open **Hot Desking**.
2. Choose campus, floor or area, and date. Live availability is shown.
3. Pick a desk and confirm. One credit is used, or you pay online if you have no valid credits.
4. You get a confirmation email and a **QR desk pass** (code starts BW-HOT) in the app.
5. On the day, show the QR at reception or the turnstile to check in. Gate and Wi‑Fi access work only for your booking day.

Rules:

- You cannot book a past date.
- Cancel any time **before check-in** from your bookings list. Credit bookings get the credit back. Paid bookings get a refund started to the original payment method.
- Checked-in or completed bookings cannot be cancelled.
- **No-show:** if you do not check in within 30 minutes of the start, the desk is released automatically. **[Confirm]** the credit is not returned in that case.

### Flow 3: Meeting rooms, boardroom and call rooms

1. Open **Meeting Rooms**.
2. Pick the room, date and time on the timeline. The hourly rate and credits needed are shown before you confirm.
3. Confirm. What happens next depends on who books:
   - **Founder / company admin:** confirmed at once, using company credits.
   - **Team member:** sent to the founder as a request (Pending approval). The slot is held. You are notified when the founder approves or rejects it in My Workspace → Room Approvals.
   - **Individual member:** pay online to confirm (on the website; card payment for meeting rooms is not yet in the mobile app).
4. Once confirmed you get a confirmation email and a booking ticket (code starts BW-MEE).

Rules:

- Minimum 15 minutes. Book up to **30 days ahead**. No bookings in the past.
- If the room is taken: "This room is already booked for the selected time interval." Pick another time or room.
- **Company credits [Confirm]:** each company gets a monthly allotment (system default 20 meeting room credits), shared by the whole company. Credits reset on the 1st of each month and do not carry over. A low-balance email goes out at 20% left. Once credits run out, extra hours are billed as overage on the next monthly invoice.
- **Cancelling or moving:** allowed only before the start time. Free if done before the free-cancellation time shown on the booking. **[Confirm]** the system default is 1 hour before start; the website terms say 2 hours.
- Late cancellation (inside that window): company credits count as used, and paid bookings are not refunded. Early cancellation: credits are released, and paid bookings are refunded automatically.

### Flow 4: Study Hub (verified students)

| Package **[Confirm]** | Time | Price | Includes |
| --- | --- | --- | --- |
| Hourly Scholar Pass | 1 hour, same day | ₹99 + 18% GST | Study seat, high-speed Wi‑Fi, beverages, digital library |
| Full Day Study Pass | 12 hours, same day | ₹499 + 18% GST | Above plus tablet access and meals |
| Monthly Scholar Bundle | 30 days | ₹7,999 + 18% GST | Above plus priority seating |

1. Wait for the ID approval email (section 3). Until then the Study Hub shows the verification status and booking is locked.
2. Open **Study Hub**, pick a package, date, time and a seat zone (Quiet Zone, Focus Area or Collaborative Commons).
3. Pay online. The start time cannot be more than 1 hour in the past.
4. You get a confirmation email with a session pass QR (code starts BW-STU).
5. Show the QR at reception to check in; your seat is assigned there. Check out at reception when you leave; any lent tablet or equipment is returned then.

Students may have only one open tablet request at a time. Students cannot use hot desks, meeting rooms or visitor passes. Cancellations: the booking is cancelled and an online refund is started if eligible **[Confirm]** the refund rule.

### Flow 5: Inviting a visitor

1. Open **Visitors → add visitor**.
2. Enter the visitor's name, phone, email, company, purpose, location, and expected arrival and end time.
3. Save. The visitor gets an email titled "Your BinaryWorks Visitor Pass" with a QR code, a short pass ID and arrival details (host, building, floor).
4. On arrival, the visitor shows the QR or pass ID at reception. Reception checks them in (and may take a photo or check ID) and prints a badge.
5. You get a notification: your visitor has arrived.
6. The visitor checks out at reception. Anyone not checked out is checked out automatically at the end of the day.

Rules: you can edit or cancel a pass only before the visitor arrives. Walk-in guests register at reception. Guests must sign in at the front desk and stay with their host. **[Confirm]** each member can host two guests a day in the lounge at no cost; larger groups need an event space booking.

### Flow 6: Events

- See upcoming events on the **Community** page (information only). Members register in **Events** in the portal.
- After registering you get an email with a QR ticket (code starts BW-EVE). Staff scan it at the door.
- Events have a capacity. When full, registration closes. Event statuses: Registration open, Full, Registration closed, In progress, Completed, Cancelled.
- Event space bookings need 72 hours' notice for a full refund (website terms).

### Flow 7: Wellness

- Open **Wellness** to book yoga, meditation or other programmes, nap pods, or a doctor consultation slot (one person per slot).
- You get a ticket QR for the session. Wellness and play are included with Premium and Founder memberships.

### Flow 8: Pantry and company meals

Meals: Breakfast, Lunch, Snacks, Dinner. Dates are counted in IST.

| When (before meal day) | What you can do |
| --- | --- |
| 7 or more days | Place a new meal booking |
| 3 or more days | Change counts or cancel directly |
| 2 days or 1 day | Raise a change request (needs approval) |
| On the meal day or after | Locked: no changes |

Guest meals for client meetings are requested separately in **Pantry** and need approval from the campus team.

## 6. Billing, payments, refunds and the Helpdesk

Companies are billed monthly by GST invoice; individuals and students pay online at the time of booking. Problems of any kind go through a Helpdesk ticket.

### Company invoices

- Invoices are generated on the **1st of each month** from the company's active seats, maintenance and any extras. Credit overage (extra meeting room hours or printing) comes as a separate monthly overage invoice.
- GST is 18% (CGST 9% + SGST 9%). Payment is due **within 7 days** of issue.
- Founders (and team members the founder has delegated) see invoices in **My Workspace**. They can view the balance due and download the PDF.
- To pay: open the invoice in My Workspace and tap **Pay**. Enter the amount and choose **UPI QR** (scan and pay in a UPI app, then enter your UPI ID and, optionally, the UTR), **Bank Transfer** (enter the UTR reference number) or **Card**. The payment is recorded against the invoice.
- **[Confirm]** with finance which method members should use. This invoice screen records the payment details entered; it does not go through the Razorpay online gateway used for desk, room and Study Hub bookings.
- Payments made outside the portal (cheque, cash, bank transfer) are recorded by the BW finance team.

| Invoice status | Meaning for the member |
| --- | --- |
| Issued | Sent and waiting for payment |
| Partial | Part paid; a balance is due |
| Paid | Fully paid |
| Overdue | Past the due date; please pay now. Beyond 15 days, access may be paused. |
| Cancelled | Withdrawn; nothing to pay |

### Credits (companies) **[Confirm]**

| Credit type | Default monthly allotment | Overage rate after credits run out |
| --- | --- | --- |
| Meeting room | 20 credits | Room's hourly rate, billed on the monthly overage invoice |
| Black & white printing | 100 pages | ₹2 per page |
| Colour printing | 20 pages (1 colour page = 5 credits) | ₹10 per page |

Credits belong to the company and are shared by all its members. They reset on the 1st and do not carry over.

### Individual members and students

- Hot desk bundles, day passes, meeting rooms and Study Hub passes are paid online at checkout (UPI, card, net banking).
- The confirmation email is the proof of payment. There is no invoice screen for individual members in the portal: for a GST invoice, email support@b-w.ai with the booking date and payment reference.

### Refunds

| Situation | What happens |
| --- | --- |
| Hot desk cancelled before check-in, paid with credit | Credit returned at once |
| Hot desk cancelled before check-in, paid online | Refund started to the original payment method |
| Meeting room cancelled before the free-cancellation time | Credits released; online payments refunded |
| Meeting room cancelled late (inside the window) | Credits count as used; no refund |
| Paid, but the desk was taken by someone else during payment | System cancels and refunds automatically |
| Study Hub booking cancelled | Refund started if eligible **[Confirm]** |
| Security deposit at exit | Deposit minus dues and damages, within 30 days of the final invoice being settled |

Refunds go back to the original payment method; the bank's usual processing time applies. If money left the account but no booking or receipt arrived, raise a Helpdesk ticket (category Other) with the date, amount and payment ID, or email support@b-w.ai.

### Helpdesk tickets (members)

1. Open **Helpdesk Tickets → new ticket**.
2. Add a title, description, category and contact person. Attach photos if useful (JPEG, PNG or WEBP).
3. Submit. You get a ticket number (starts TCK-) and a confirmation email.
4. Follow and reply in the ticket thread while it is Open or In Progress. Each status change is emailed to you.
5. When fixed, the team marks it Resolved. You (or your founder) can close it.

Categories: A/C, Internet, Network / IT, Power, Electrical, Plumbing, Housekeeping, Cleaning, Furniture, Maintenance, Access Card, Parking, Pantry, Security, General, Other.

| Priority (set automatically) | Categories |
| --- | --- |
| High | A/C, Power |
| Medium | Internet, Access Card |
| Low | All others |

Statuses: **Open → In Progress → Resolved → Closed.**

### Help without logging in

The public **Support** page lets anyone submit a ticket with their email, or browse short guides. Support email: support@b-w.ai.

### Complaint routing

| Complaint about | Route |
| --- | --- |
| A/C, Wi‑Fi, power, cleaning, furniture, noise | Helpdesk ticket in the right category |
| Access card or gate not working | Helpdesk ticket, category Access Card; reception can help on the spot |
| Wrong charge or invoice | Helpdesk ticket, category Other, or support@b-w.ai, with the invoice number |
| Booking or refund problem | Helpdesk ticket with booking code (BW-HOT, BW-MEE, BW-STU, BW-EVE) |
| Staff behaviour or safety | Reception immediately, then support@b-w.ai |
| Student ID rejected | Read the reason in the email; re-upload from Study Hub if asked, or raise a Helpdesk ticket |

## 7. FAQ bank: ready answers

The bot can use these answers word for word, or shorten them. Each answer follows the reply template in section 1. Answers that rely on a **[Confirm]** fact above must be checked before launch.

### General and visiting

| Question (and similar wording) | Answer |
| --- | --- |
| What is Binary Works? | Binary Works is a workspace and startup campus in Perungudi, Chennai, with private offices, desks, meeting rooms, a student Study Hub, events, wellness and startup support. Tap Book a Tour to see it in person. |
| Where are you located? / Address? | We're at Millenia Business Park - II, Dr. MGR Main Rd, Kodandarama Nagar, Perungudi, Chennai 600096, on the OMR IT corridor. The Contact page has a map link. |
| What are your opening hours? | Monday to Friday 8 am to 9 pm, Saturday 9 am to 6 pm, and Sunday is members only. Dedicated desk and private office members get 24/7 access. |
| Do you have other cities? | Chennai is open now. Hyderabad, Vijayawada and Mumbai are coming soon. Leave your details on the Contact page to hear first. |
| How do I contact you? / Phone number? | Email support@b-w.ai or send a message from the Contact page; a community lead replies within 2 business hours. |
| Can I visit / see the space? | Yes. Book a free 30-minute tour from the Book a Tour page and pick a slot that suits you. |
| Can I try before I commit? | Yes. Book a tour and you get a free day pass on the same visit so you can work a full day with us. |
| Is parking available? | Two-wheeler parking is complimentary. Reserved four-wheeler bays in the basement are subject to availability. Ask during your tour. |
| Is there food / a cafe? | Yes, a cafe with a vegan and healthy menu, unlimited filter coffee, and a zero-waste DIY kitchen. Member companies can pre-book meals in Pantry. |
| What are the house rules? | Keep calls in phone booths and the quiet zone quiet. Guests sign in at the front desk and stay with their host. No smoking anywhere, and no alcohol outside approved events. |
| Are you hiring? | See open roles on the Careers page. If nothing fits, use the Contact form and we'll keep your details on file. |

### Plans and pricing

| Question | Answer |
| --- | --- |
| How much does a desk / office cost? | Private offices, dedicated desks and memberships are priced to your team. Tap Request a Quote and we'll email you an official quote. |
| What plans do you have? | Open, Pro, Premium and Founder. Open gives shared workspace and events; Pro adds a dedicated desk; Premium adds wellness, mentor hours and lab access; Founder adds investor events and pitch practice. Each has a Request quote button. |
| Do you offer day passes? | Yes. Day passes include a hot desk, high-speed Wi‑Fi, unlimited filter coffee and meeting room credits. Sign up as an Individual Member and book in Hot Desking. |
| How much is a hot desk? | Bundles are ₹2,250 for 5 days, ₹4,000 for 10 days and ₹7,000 for 20 days. A single day is priced per desk area and shown at checkout. |
| What's the notice period / minimum term? | Flexi and dedicated desks run month to month with 30 days' notice. Private suites are on a six-month agreement. Your quote shows your exact terms. |
| Is there a security deposit? | Yes, for dedicated desks and private suites. The amount is on your quotation and is refundable at exit, minus any dues. |
| Do prices include GST? | GST of 18% is added to workspace fees and Study Hub passes. Your quote and checkout show the full amount. |
| Do you have virtual office / company registration address? | That isn't listed as a standard plan. Please ask through the Contact page. |
| Enterprise / large team space? | Binary Enterprise offers managed offices, branding and a named account manager on custom pricing. Tap Book a site visit on the Enterprise page. |

### Accounts

| Question | Answer |
| --- | --- |
| How do I sign up? | Tap Sign in, then Sign up. Choose Individual Member for yourself, Company / Team for a business, or Student for the Study Hub. |
| I didn't get my welcome email / password. | Check spam first. Individual and student emails can be resent from the sign-up success screen; employees should ask their company admin to resend the invite. Still nothing? Email support@b-w.ai. |
| I forgot my password. | On Sign in, tap Forgot Password?, enter your email and tap Send Reset Link, then follow the email. |
| Reset link says invalid or expired. | Links expire. Request a new one from Forgot Password? and use the latest email. |
| How do I add my employees? | Founders invite staff from My Workspace, one by one or by CSV, and can assign seats there. |
| Can my colleague pay invoices for us? | Yes. The founder can give them "Pay invoices" rights under Team Access. |
| Can I share my membership? | No, a membership is personal and can't be shared or transferred without written approval. |

### Bookings

| Question | Answer |
| --- | --- |
| How do I book a meeting room? | Open Meeting Rooms, pick a room and a time on the timeline, and confirm. Founders are confirmed at once; team members' bookings go to the founder for approval; individual members pay online. |
| How far ahead can I book a room? | Up to 30 days ahead, for at least 15 minutes. |
| Can I cancel a meeting room? | Yes, before it starts. It's free if you cancel before the free-cancellation time shown on your booking; later than that, credits count as used and payments aren't refunded. |
| Do unused meeting credits roll over? | No. Credits reset on the 1st of each month. |
| What happens when our credits run out? | You can still book. Extra hours are billed on your next monthly overage invoice. |
| How do I book a hot desk? | Open Hot Desking, choose campus, area and date, pick a desk and confirm with a credit or pay online. Show the QR pass at reception on the day. |
| Can I cancel a hot desk? | Yes, any time before you check in. Credits come back straight away; online payments are refunded to your original method. |
| I missed my hot desk booking. | If you don't check in within 30 minutes of the start, the desk is released. Please book again for another day. |
| Can students book meeting rooms or hot desks? | No. Student accounts can book Study Hub seats, events and wellness only. |
| How do I register for an event? | See events on the Community page, then register in Events in the member portal. Your QR ticket arrives by email. |
| Can I book yoga / a doctor / a nap pod? | Yes. Members book these in Wellness. Wellness is included with Premium and Founder plans. |

### Visitors

| Question | Answer |
| --- | --- |
| How do I invite a guest? | Open Visitors, add your guest's details and arrival time, and save. They get an email pass with a QR code to show at reception. |
| My guest didn't get the pass. | Check the email address on the visitor entry and ask them to look in spam. They can also give their name and your name at reception. |
| How many guests can I bring? | Each member can host two guests a day in the lounge at no cost. Larger groups need an event space booking. |
| Can I change or cancel a visitor? | Yes, until they arrive, from Visitors. |
| Will I know when my visitor arrives? | Yes. You get a notification as soon as reception checks them in. |

### Study Hub

| Question | Answer |
| --- | --- |
| What is the Study Hub? | Quiet study seats for verified students, with Wi‑Fi, beverages and a digital library. Passes are hourly, full-day or monthly. |
| How much does it cost? | ₹99 per hour, ₹499 for a 12-hour day, or ₹7,999 for 30 days, each plus 18% GST. |
| Who can join? | Students with a valid student ID or bonafide certificate: school (10th, 12th), college (UG/PG) or vocational. |
| How long does verification take? | Our team reviews IDs and emails you the result. If it's taking long, raise a Helpdesk ticket or email support@b-w.ai. |
| My ID was rejected / resubmission requested. | Read the reason in the email. For resubmission, upload a clear, valid ID from the Study Hub page (PDF, JPG or PNG, up to 2 MB). |
| Why can't I book? | Booking unlocks only after your ID is approved. The Study Hub page shows your current status. |
| Can I borrow a tablet? | Yes. The Full Day and Monthly passes include tablet access. Request one in Study Hub; it's handed over and returned at reception. |

### Billing

| Question | Answer |
| --- | --- |
| When will I get my invoice? | Company invoices are generated on the 1st of each month and are due within 7 days. |
| How do I pay my invoice? | Open My Workspace, open the invoice and tap Pay. Choose UPI QR or Bank Transfer and enter the UTR reference so finance can match it. |
| What if I pay late? | Beyond 15 days overdue, access may be paused until the balance is cleared. Please pay or contact us early if there's an issue. |
| I need a GST invoice for my day pass. | Email support@b-w.ai with the booking date and payment reference, and we'll share it. |
| When will I get my refund? | Refunds go back to your original payment method on your bank's usual timeline. If it's late, raise a Helpdesk ticket with your payment ID. |
| When do I get my deposit back? | Within 30 days of your final invoice being settled, minus any dues or damages. |

### Startup and ecosystem

| Question | Answer |
| --- | --- |
| Who can apply to the Startup Launchpad? | Teams of two or more with a working prototype or early revenue. Cohorts start in January and July, and applications are open all year. Apply via the Contact page. |
| What does Launchpad give me? | Workspace, mentors, legal, HR and tech services, cloud credits, pitch preparation, demo days and investor introductions. Terms are agreed individually. |
| Do you have labs? | Yes, Binary Research Labs covers AI, robotics, IoT, cybersecurity, 3D printing and drones. Access is included with Premium, Founder and Launchpad. |
| I'm an investor. | You're welcome any day. Come for a demo day or arrange a private session with the cohort; Book a Tour or use the Contact page. |
| Tell me about the Business School. | It's a selective, full-time programme where you learn by building: apply online, interview, a short build task, then enrol. Book a Tour to sit in on a session. |

### Access, parcels, parking, hardware and account

| Question | Answer |
| --- | --- |
| I lost my access card. | Please tell reception straight away so the card can be blocked, then raise a Helpdesk ticket with category Access Card. |
| My QR / card isn't opening the gate. | Turn up your screen brightness, or ask reception to check you in. If it keeps failing, raise a Helpdesk ticket under Access Card. |
| Can my guest go to another floor? | Yes. Open the visitor in Visitors and request extra doors with a reason; our security team reviews it before the visit. |
| Has my parcel arrived? | You get an email when reception logs a parcel for you, and you can see it in Visitors, under Deliveries. Collect it at reception. |
| How do I get a parking spot? | Two-wheeler parking is free. Four-wheeler bays are allocated to companies; your founder assigns a bay and registers your vehicle number in My Workspace, under Parking Passes. |
| The gate didn't recognise my car. | Check with your founder that your vehicle number is registered, then raise a Helpdesk ticket under Parking. |
| My laptop / chair from BW is faulty. | Raise a Helpdesk ticket with the asset tag from the BW sticker, and the facilities team will repair or swap it. |
| How do I move an employee to another seat? | Founders do this in My Workspace, under Company Seats. To add seats, email support@b-w.ai for a revised quote. |
| My team member booked a room; what do I do? | Open My Workspace, then Room Approvals, and approve or reject the request. |
| How do I change my password? | Go to Settings, enter your current password, then a new one with 8+ characters, upper and lower case, a number and a special character. |
| How do I change my login email? | Email support@b-w.ai from your registered email. |
| How do I update our bank details for refunds? | Founders update them in Settings; you'll need to confirm with your current password. |
| Is there a mobile app? | [Confirm before launch: say yes with store names only once the app is published.] |
| How do I apply for a job? | Open Careers, choose a role, tap Apply for this role, and attach your resume (PDF or Word, up to 5 MB). |
| Where do I see my notifications? | Tap Notifications in the portal; most alerts are also emailed. |

## 8. Troubleshooting: messages people see and what to say

When someone quotes an on-screen message, match it here and give the fix. If the message is not listed, ask for a screenshot and route to a Helpdesk ticket or support@b-w.ai.

### Sign-in and accounts

| Message on screen | What it means | What the bot says |
| --- | --- | --- |
| Invalid email or password. | Email or password is wrong. | Check the email spelling and try again, or tap Forgot Password? to reset. |
| Too many attempts. Please try again later. | Too many sign-in tries from this network. | Wait about 15 minutes, then try again or reset your password. |
| Account access is restricted. Please contact systems administrator. | The account is suspended or locked. | Email support@b-w.ai from your registered email; we can't change this in chat. |
| Link Invalid or Expired | Old or used reset link. | Request a new link from Forgot Password? and use the newest email. |
| Direct account creation is disabled. Please submit a Workspace Application for approval. | Companies can't self-create accounts. | Use Sign up → Company / Team, or Request a Quote. |
| Too many invitations sent to this email today. | Invite resend limit reached. | Your admin can try again tomorrow. |
| File size exceeds 2 MB limit | Student ID file too big. | Compress or rescan the ID as a PDF, JPG or PNG under 2 MB. |
| Access Denied — No Workspace Assignment | Signed in, but not yet linked to a company or role. | If you're an employee, ask your company admin to check your invite; otherwise email support@b-w.ai. |

### Bookings

| Message on screen | What it means | What the bot says |
| --- | --- | --- |
| This room is already booked for the selected time interval. | Time clash. | Pick a different time or another room. |
| Meeting room bookings can only be made up to 30 days in advance. | Date too far ahead. | Choose a date within the next 30 days. |
| Cannot book meeting rooms in the past. | Start time has passed. | Pick a future time. |
| Price not set for this room. Please contact the admin. | Room not ready for booking. | Choose another room, or raise a Helpdesk ticket so the team can fix it. |
| Cannot cancel a booking after its start time. | Too late to cancel or move. | Bookings can only be changed before they start. |
| Student accounts are not permitted to book meeting rooms or call rooms. | Students have no meeting room access. | Students can use the Study Hub, events and wellness. |
| Booking with card payment isn't available in the app yet. Please use the website. | Individual paid room bookings are web-only. | Book this room on the website. |
| Cannot book a hot desk for a past date. | Date in the past. | Pick today or a future date. |
| Selected desk does not exist or is unavailable. | Desk was just taken or closed. | Refresh and pick another desk. |
| Insufficient or expired Hot Desk bundle credits | No valid credits left. | Buy a bundle or pay for the day online. |
| Hot desk feature is not available for your role. | Account type has no hot desking. | Team members use their company seat; students use the Study Hub. |
| Checked-in or completed bookings cannot be cancelled. | Already used. | No change is possible for that booking. |
| Only approved students can book Study Hub passes. | ID not yet approved. | Wait for the approval email, or re-upload your ID if asked. |
| Duplicate active booking detected for this user and time slot. | You already have a booking then. | Check your bookings list; no need to book twice. |

### Visitors, payments and food

| Message on screen | What it means | What the bot says |
| --- | --- | --- |
| Visit end time must be after the start time. | Times entered backwards. | Fix the arrival and end times. |
| Only visitors before check-in can be cancelled. | Visitor already arrived. | Once checked in, the visit can't be cancelled; reception checks them out. |
| Student accounts are not permitted to access visitor management. | Students can't invite visitors. | Guests can sign in at reception directly. |
| Payment already used: This transaction has already been credited to another booking. | Duplicate payment confirmation. | Check your bookings; if money is missing, raise a ticket with the payment ID. |
| Food bookings must be submitted at least 7 days before the meal date. | Too late for a new booking. | Choose a date 7+ days ahead; for nearer dates, raise a change request on an existing booking. |
| Too many requests. Please try again later. | Form sent too often. | Wait a few minutes and try once more. |

### Common situations without an error

| Situation | What the bot says |
| --- | --- |
| Paid but no confirmation | Wait a few minutes and check email (and spam). If nothing arrives, raise a Helpdesk ticket with the payment ID. If the desk was taken during payment, a refund is started automatically. |
| QR pass won't scan at the gate | Increase screen brightness, or show the pass at reception, who can check you in. Hot desk passes work only on the booked day. |
| Can't see a menu item mentioned here | That feature isn't part of your account type (see the table in section 5). |
| No confirmation email for a tour or enquiry | The request is still saved; our team will call or email you. |

## 9. Routing, hand-off to humans, glossary and launch checklist

### Intent router

Match the person's question to an intent, then answer from the listed section.

| Intent | Typical words | Answer from |
| --- | --- | --- |
| About / location / hours / contact | where, address, timings, open, phone, email | Section 2, FAQ General |
| Visit | tour, visit, see the space, trial | Section 4 Flow A |
| Pricing / plans | price, cost, plan, membership, quote, rent | Section 2 plans, Section 4 Flow C, FAQ Plans |
| Sign-up / login | register, sign up, login, password, OTP, invite | Section 3, Section 8 |
| Hot desk / day pass | day pass, hot desk, flexi, bundle, credits | Section 5 Flow 2 |
| Meeting room | meeting room, boardroom, conference, call room, approval | Section 5 Flow 3, Section 10 approvals |
| Study Hub | student, study, library, ID verification, tablet | Sections 3 and 5 Flow 4 |
| Visitors | guest, visitor, pass, client visit, extra doors | Section 5 Flow 5, Section 10 |
| Events / wellness / food | event, workshop, yoga, doctor, nap, lunch, meal, pantry | Section 5 Flows 6–8 |
| Billing / refunds | invoice, payment, GST, refund, deposit, overdue | Section 6 |
| Problem / complaint | not working, broken, AC, Wi‑Fi, complaint | Section 6 Helpdesk and complaint routing |
| Access | access card, QR, gate, turnstile, door, lost card | Section 10 Access |
| Parcels | courier, parcel, package, delivery, Amazon | Section 10 Parcels |
| Parking | parking, car, bike, vehicle, bay, number plate | Section 10 Parking |
| Hardware / seats | laptop, monitor, chair, asset, seat, floor plan | Section 10 Hardware and Floor plan |
| Account settings | change password, email, profile, bank details, dark mode, notifications | Section 10 Settings and Notifications |
| Mobile app | app, Android, iPhone, download | Section 10 Mobile app |
| Careers | job, hiring, vacancy, apply, resume | Section 10 Careers |
| Startup / ecosystem | launchpad, incubation, investor, labs, school, services | Section 2, FAQ Startup |
| Leaving | exit, cancel membership, notice, move out | Section 4 Flow F |

### When to hand off to a human

Hand off at once when the person:

- asks about their own account, invoice, payment status, refund status or booking that the bot cannot see;
- reports a safety issue, emergency, harassment, theft or injury (tell them to go to reception or call emergency services first);
- wants a discount, waiver, contract change, extension or exception;
- is upset after two bot replies, or asks for a person;
- asks a legal, tax or contract-interpretation question.

| Who is asking | Hand-off route |
| --- | --- |
| Not yet a member | Contact page form (reply within 2 business hours), or Book a Tour |
| Member | Helpdesk ticket in the portal; reception desk if on campus |
| Anyone, any topic | support@b-w.ai |

Hand-off line: "I'll pass this to our team so they can check your account. Please [raise a Helpdesk ticket / use the Contact form / email support@b-w.ai] with [booking code, invoice number or payment ID], and they'll get back to you."

### What the bot must not answer

- Account data, personal data of other members, who is in the building, or visitor lists.
- Internal systems, staff tools, security, CCTV, access-control hardware or software details.
- Anything about features marked "planned": a mentor booking portal, investor deal room, Launchpad cohort dashboard and Aadhaar e-sign are not live. Say: "That isn't available online yet. Please ask our team via the Contact page."
- Prices not listed in this document.

### Glossary

| Term | Plain meaning |
| --- | --- |
| Hot desk / flexi desk | Any free desk, booked by the day |
| Dedicated desk | Your own fixed desk, 24/7 |
| Private office / cabin / suite | A lockable room for one team |
| Bundle | Prepaid pack of hot desk day credits |
| Credits | Prepaid units: 1 hot desk credit = 1 day; company credits cover meeting rooms and printing |
| Overage | Usage beyond monthly credits, billed on the next invoice |
| My Workspace | The member portal home for founders and team members |
| Founder / company admin | The main account of a member company |
| Quotation | The official price and terms document sent by secure link |
| Lock-in | Minimum period before you can exit without penalty |
| Access pass / QR pass | QR code for gates and reception check-in |
| Pass codes | BW-HOT hot desk, BW-MEE meeting room, BW-STU Study Hub, BW-EVE event, TCK- Helpdesk ticket, BW-QT- quotation |
| Helpdesk | The member support ticket system |
| IST | India Standard Time; all times on the platform use it |

### Before launch: facts to confirm with operations

- [ ] Public phone number (none is set; the Support page shows a placeholder number that must not be used)
- [ ] Opening hours (currently the system defaults)
- [ ] Meeting room free-cancellation window: system default 1 hour vs website terms 2 hours
- [ ] Security deposit: system default 2 months vs website terms 1 month
- [ ] Private suite notice period: 30 days (FAQ) vs 60 days (terms)
- [ ] Hot desk bundle prices and whether they include GST
- [ ] Study Hub package prices and the cancellation refund rule
- [ ] Monthly credit allotments and print overage rates
- [ ] Two free lounge guests per member per day, and parking terms
- [ ] Whether hot desk no-shows lose the credit
- [ ] Day pass inclusions (FAQ mentions meeting room credits)
- [ ] Launchpad cohort months (January and July)
- [ ] Final FAQ, Terms and Privacy text: the code marks the current wording as sample text
- [ ] How members should pay invoices: the My Workspace Pay screen records UPI, bank transfer or card details without the Razorpay gateway
- [ ] Access card replacement fee (draft terms: to be decided)
- [ ] Four-wheeler parking charges and how a company requests extra bays
- [ ] Whether the mobile app is published, and its store names
- [ ] A live feed (or a regular update routine) for event lists, tour slots, job roles and room and desk prices

### Sources in the codebase

Website pages (Home, FAQ, Memberships, Spaces, Contact, Book a Tour, Request a Quote, Support, Terms, Privacy and the ecosystem pages); website and tour defaults; the hot desk, meeting room, Study Hub, visitor, Helpdesk, pantry and credit-settings modules; database seed data for bundles and packages; and the project's role and flow documentation. Re-check this document whenever those defaults change in the admin panel.

## 10. More member topics

These topics complete the member experience: getting in the door, parcels, parking, hardware, the floor plan, approvals, account settings, the mobile app and careers. The last part lists the live data the bot needs from the system.

### Access cards, door QR and gates

- Every active member has a **digital access pass (QR)** in My Workspace. It opens the turnstiles and is used for check-in at reception. Some members also have a physical access card or NFC credential.
- Founders and team members keep access while their company is active (including while on notice). Access stops on the exit date or if the member is deactivated.
- Hot deskers get gate access only on the day of a confirmed hot desk booking. Students get access only with an approved ID and an active Study Hub session or booking.
- Meeting room doors open for the booked room around the booking time.
- Founders can see each employee's card status (has card / no card) and assigned doors in **Door Access**. They cannot change doors themselves.
- Card lost, damaged or not working: tell reception straight away, then raise a Helpdesk ticket with category **Access Card**. Access cards remain BW property and must be returned at exit. **[Confirm]** the card replacement fee: the draft terms say it is still to be decided.
- QR not scanning: raise screen brightness and hold it steady, or ask reception to check you in.

### Extra doors for a visitor

- A visitor pass opens the gate and lobby doors by default.
- If a guest needs another area, the host opens the visitor in **Visitors** and requests extra doors. Pick a reason (Meeting in another area, Delivery or maintenance, VIP guest, Training or event, Other) and add a note of 15 to 300 characters.
- BW's security and facilities team reviews the request. Statuses: Pending review, Approved, Partially approved, Rejected. Approved doors are added before the visit. The host can cancel a pending request.

### Courier and parcel deliveries

1. Reception logs every parcel that arrives: courier name, tracking number, item and where it is kept.
2. The recipient gets an email: "New delivery received at reception", with those details and the time logged (IST).
3. Members see their parcels in **Visitors → Deliveries**: Pending (waiting at reception) or Collected. Founders see parcels for the whole company; individual members see only their own.
4. Collect the parcel at reception; it is then marked Collected.

The bot cannot check whether a parcel has arrived. It sends the person to Visitors → Deliveries or to reception.

### Parking and vehicles

- Two-wheeler parking is complimentary. Four-wheeler bays in the basement are allocated to companies, subject to availability. **[Confirm]** charges for four-wheeler bays.
- Founders open **My Workspace → Parking Passes** to assign each company bay to an employee and register the vehicle number. The campus gate reads number plates automatically, so registered vehicles are let in.
- Team members see **Campus Access & Parking** in My Workspace, showing whether their gate pass is active.
- Visitors arriving by car: reception issues a vehicle gate pass (pass code, vehicle number, vehicle type).
- Problems (bay taken, gate not opening, wrong plate): Helpdesk ticket, category **Parking**.

### Company hardware (assets)

- BW can allocate hardware to a company or an employee: laptops, displays, ergonomic chairs and other IT, furniture or AV items.
- Founders see them in **My Workspace → Allocated Assets**, including any assignment to a team member.
- Each item carries a BW QR sticker. Scanning it shows details only to a signed-in user from the company that holds it.
- Hardware remains BW property. Damage caused by the company can be charged or deducted from the deposit at exit.
- Fault, repair or swap: Helpdesk ticket (category Furniture, Network / IT or Maintenance) with the asset tag on the sticker.

### Floor plan and seats

- Founders can view their seats on the **Floor Plan**, in 2D or 3D, and open **My Workspace → Company Seats** to see seat code, type, location, start date, rent and maintenance, and the assigned employee.
- Founders can assign, move or free seats for employees from Company Seats. Adding seats or changing rent goes through the BW team (email support@b-w.ai for a revised quote).
- Team members see their own seat and floor under **My Assigned Workspace / Seat**.
- Seat statuses: Available, Allocated, Occupied, Blocked, Maintenance, Inactive.

### Meeting room approvals (founders)

- When a team member books a meeting room or call room, it becomes a request with status Pending approval. The slot is held meanwhile.
- The founder sees it in **My Workspace → Room Approvals** (a badge shows the count) and taps Approve or Reject.
- On approval the booking is confirmed using company credits, and the team member is notified. On rejection the slot is released.
- Founders' own bookings are confirmed at once.

### Notifications

- The bell / **Notifications** page lists in-app alerts. Most are also emailed.
- You are notified about: booking confirmed, approved or cancelled; visitor arrived; parcel received; invoice issued; payment received; Helpdesk ticket updates; Study Hub ID decisions; low or exhausted company credits.
- "No notifications yet" simply means nothing has happened on the account.

### Settings

| Area | What you can do | Who |
| --- | --- | --- |
| Profile | View name, email and contact details | Everyone |
| Password | Change password: current password, then a new one with 8+ characters, an uppercase and a lowercase letter, a number and a special character | Everyone |
| Theme | Light or dark mode | Everyone |
| Company profile | Contact person, email, phone, billing / registered address, logo | Founder, or a team member with "Edit company profile" rights |
| Bank details | Bank name, account holder, account number, IFSC (used for refunds). Saving needs your current password. | Founder, or a team member with bank rights |
| Contract details | Read only: agreement start and end, contract status, lock-in, notice period, payment terms, deposit | Founder |

To change a login email, or anything read-only, email support@b-w.ai.

### Mobile app **[Confirm]**

- The code supports a BW mobile app with: access pass, hot desk, meeting rooms, visitors, pantry, Helpdesk tickets, invoices, Study Hub and notifications, depending on the account type.
- Meeting rooms that need card payment (individual members) can be booked only on the website for now.
- Confirm whether the app is published, and its store names, before the bot mentions it.

### Careers

1. Open **Careers** and pick an open role. Closed roles show "Position closed".
2. Tap **Apply for this role**. Enter full name, email, phone, an optional profile or portfolio link and website, and a short note.
3. Attach a resume: PDF or Word, up to 5 MB.
4. Tick consent: Binary Works keeps the application for up to 6 months, then deletes it.
5. Submit. The screen confirms "Application received."

No matching role? Use the Contact form and the team will keep your details on file. Staff perk: a full membership for a friend of the employee's choice.

### Live data the bot needs from the system

Some answers change often and are not fixed in the code. Connect the bot to these public website data sources, or update this document when they change:

| Data | Where it lives | Why the bot needs it |
| --- | --- | --- |
| Opening hours, phone, support email, plan cards, coming-soon cities | Website settings (admin) | Basic facts and plan names |
| Upcoming public events | Community page event list | "What's on this week?" |
| Tour slots | Book a Tour availability | "Are there tours on Saturday?" |
| Open job roles | Careers job list | "Are you hiring a designer?" |
| Campuses and space types shown | Locations and Spaces pages | "Do you have a podcast studio?" |
| Meeting room hourly rates, hot desk day price | Admin-set per room / desk area | Price questions; otherwise say the price shows at checkout |
| Hot desk bundles, Study Hub packages | Admin catalogue | Prices may change from the defaults in this document |
