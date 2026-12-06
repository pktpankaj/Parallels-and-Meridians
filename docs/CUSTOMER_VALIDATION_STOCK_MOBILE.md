# Customer Validation: Distributor Stock Alerts and Mobile App

Status: Confirmed customer-requested requirements; not implemented.
Date: 2026-12-06
Context: Potential customers explicitly requested (1) distributor/staff reporting of stock shortages to the supplying company with alerts and delivery follow-through, and (2) a real mobile app as an essential product capability. These are qualitative conversations, not confirmed purchases.

## Core stock-to-delivery journey
Authorized distributor or location reports low/out-of-stock or need -> supplier/company notified by in-app and push alert (optional email) -> request triaged and approved or automated according to policy -> purchase/fulfillment and stock allocation -> delivery scheduled and dispatched -> mobile proof of delivery and receipt -> inventory reconciled, audit logged, dashboards updated.

## Module mapping (within existing 40)
- M18 Purchasing & Suppliers: distributor/supplier relationships, reorder requests, approval, PO/fulfillment status, authorized partner access.
- M24 Inventory & Stock: SKUs, units, multi-location and warehouse inventory, thresholds, shortages, reservations, movements, barcode/QR scanning, reconciliation and alerts.
- M20 Planning & Dispatch: delivery jobs, allocation, routes and scheduling.
- M21 Technician Field Execution: driver/delivery mobile tasks, proof of delivery, recipient confirmation and exceptions.
- M26 Customer Portal: scoped distributor/customer portal for shortages, orders, status and delivery confirmation.
- M27 Communications & Automation: low-stock and request alerts, push notifications, escalation, approval rules, reminders and delivery status messages.
- M29 Reporting & Analytics: shortage rate, replenishment lead time, fill rate, service level, delivery performance and stockout trends.
- M30 AI Assistance / M31 Optimization: explainable replenishment suggestions, demand signals, delivery planning and human-controlled automation.
- M13 Employee Mobile Portal / M21 / M26 / shared M07 services: mobile-first experiences and role-specific app workflows.

## Mobile app: mandatory product channel
A real installable mobile experience is a launch-critical requirement, not merely a responsive website. Start with a high-quality installable PWA supporting push where supported, camera scanning, offline-first queueing and synchronization, then plan native iOS/Android packaging or dedicated apps where OS/background/hardware capabilities and customer distribution requirements justify it. Confirm customer expectations for App Store/Google Play availability explicitly; a PWA alone may not meet the stated need. Preserve the finalized Django/HTMX/Tailwind/selective React backend/frontend architecture; expose secure DRF APIs for mobile clients. Support five launch languages and role-specific navigation.

## Enterprise standards and safeguards
- Stock and delivery Kanban, actionable dashboards, configurable rules and notifications; no CRUD-only completion.
- Tenant isolation, distributor-to-company relationship-based sharing, role-based permissions, audit logs, idempotent fulfillment, accurate stock reservations and concurrent updates.
- Explicit approval and limits for autonomous purchasing and financial commitments.
- Mobile offline conflict handling, push opt-in, reliable retries, camera permissions, accessibility and performance testing.
- Acceptance tests: distributor flags shortage; authorized company receives alert; request advances to delivery; proof of delivery reconciles stock; offline queued event syncs exactly once; unauthorized distributors cannot see other tenants' stock.
- Pilot research: identify distributor role and who owns stock, who supplies whom, number of sites, notification urgency, mobile OS, app-store expectation, barcode needs, and offline connectivity.
