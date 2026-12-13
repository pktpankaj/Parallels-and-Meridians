# Business Spend & Expense Management — Implementation To-Do
Status: Approved for roadmap inclusion; not implemented.
Decision: Extend existing 40 modules; do not create M41 or become a fintech provider.

## P0 — Core release
- [ ] M13: Mobile and desktop employee expense claims; photo/attachment capture, drafts, submission, review and status.
- [ ] M13/M30: OCR-assisted receipt extraction (merchant, date, amount, tax, currency) with user verification and error handling.
- [ ] M13/M27: Mileage and travel expense claims with configurable jurisdiction/company rates.
- [ ] M27/M04: Configurable multi-level approvals, delegation, reminders, audit history and notifications.
- [ ] M18: Supplier invoice intake, document capture, approval routing and duplicate checking.
- [ ] M16/M18: Department/project/cost-centre budgets; commitments, actual spend, limits and approval warnings.
- [ ] M16: Link expenses to jobs, projects and customers; support permitted customer rebilling.
- [ ] M17: Reimbursement payable records, accounting handoff and payment status (no direct funds movement).
- [ ] M07: Shared tenant-isolated expense/receipt/approval/budget data contracts, permissions, audit and document storage.

## P1 — Advanced controls
- [ ] M18/M27: Configurable expense policies, category caps, exception review and escalation.
- [ ] M29/M30: Rules-first duplicate/anomaly detection, explainable AI risk suggestions and human review.
- [ ] M05/M17: Multi-currency, tax/VAT fields and country-aware configurable rules; validate jurisdictional compliance.
- [ ] M28: CSV/accounting exports and supported accounting integrations with reconciliation status.
- [ ] M29: Spend dashboards by team, project, supplier and category; budget variance.

## P2 — Intelligence and imports
- [ ] M28: Import card transaction data from authorized providers and match to receipts/claims; do not issue cards.
- [ ] M29/M30/M31: Spend forecasts, unusual-spend signals and optimization suggestions.

## UX and plan entitlement work
- [ ] Design employee claim flow, manager approval inbox, finance review workspace, supplier invoice workspace, budget dashboard and mobile receipt capture.
- [ ] Use subtle translucent locks and clear upgrade explanations for unavailable features, per docs/MASTER_WIREFRAME_BLUEPRINT.md.
- [ ] Proposed (not finalized): Evolve = manual claims and receipt capture; Elite adds OCR, approvals and supplier invoice automation; Enterprise adds advanced budgets/policies and accounting integrations; Eminence adds predictive spend intelligence.
- [ ] Define usage limits and OCR/AI processing allowances in the central M06 entitlement catalogue before publishing prices.

## Boundaries and acceptance
- [ ] No banking, wallet, card issuance, stored funds, payment settlement or unlicensed payment initiation. Integrate with licensed providers if future requirements justify it.
- [ ] Validate legal/tax/archiving requirements for each supported jurisdiction; never claim certifications without evidence.
- [ ] Test end-to-end technician purchase → receipt → extraction → job costing → policy/budget → manager approval → finance handoff → reporting.
- [ ] Enforce permissions and tenant boundaries server-side; test duplicates, rejected claims, reversals, partial approvals, currency conversion and offline sync.
- [ ] Maintain clear status distinctions: planned, implemented, tested, deployed and approved.
