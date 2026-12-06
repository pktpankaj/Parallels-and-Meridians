# Rice Producer: Shop / Agency Replenishment Workflow

Status: Customer-validated requirement, planned (not implemented)
Date: 2026-12-06

## Confirmed customer context
A rice production company supplies many shops/agencies that sell its rice. When a shop/agency is short of stock, its user must report the shortage from an app. The producer receives a notification and a to-do/delivery task so its team can arrange and complete delivery.

## Required end-to-end workflow
1. Producer manages rice SKUs (bag size, unit, packaging), warehouses, shops/agencies and authorized users.
2. Shop/agency mobile user selects SKU, current stock (if known), requested replenishment quantity, urgency and optional note/photo; submits a shortage/replenishment request.
3. System immediately notifies the producer's assigned distribution/fulfillment team via in-app/push (and optionally email/SMS). Creates a trackable fulfillment to-do with shop, SKUs, requested quantities, priority, timestamp and assignee.
4. Distribution team manages requests on Kanban: New -> Review -> Approved -> Picking -> Scheduled -> Out for Delivery -> Delivered -> Confirmed; rejected/partial/backorder/cancelled paths supported. Duplicate detection and consolidation of requests from the same shop.
5. Inventory checks availability and reserves stock when approved; shortage can trigger production planning alert or backorder (not a full manufacturing ERP by default).
6. Dispatcher groups deliveries, assigns vehicle/driver and route/time window; driver uses mobile task list, navigation link and proof of delivery.
7. Shop/agency confirms received quantities; partial deliveries and discrepancies are recorded; request closes only after reconciliation.
8. Producer dashboard shows open shortages, urgent requests, outstanding to-dos, delivery performance, stock by SKU/location and fulfillment history.
9. Optional reorder points and demand forecasting can proactively suggest replenishment; human approval for purchases/financial commitments.

## Mobile app — mandatory
Role-specific installable mobile experience for shop staff, producer managers and delivery drivers. Support push notifications where supported, barcode/QR scanning when useful, photo attachments, offline queueing and conflict-safe synchronization. Validate whether customer explicitly requires Apple App Store/Google Play apps; PWA may be an initial channel but is not assumed to satisfy app-store requirements. DRF APIs support future dedicated mobile clients.

## Existing 40-module mapping
- M03/M04: producer, shop/agency organizational hierarchy, user roles and scoped access; support independently owned agencies via explicit sharing relationships if needed.
- M07: push/in-app notifications, file uploads, audit and workflow events.
- M18: supplier/agency replenishment requests and fulfillment.
- M20: delivery planning and dispatch.
- M21: driver task execution, proof of delivery and shop confirmation.
- M24: multi-location SKU stock, thresholds, reservations, movements and reconciliation.
- M26: agency/shop portal and order status.
- M27: shortage triggers, notifications, to-do creation, reminders and escalations.
- M29: dashboards, KPIs and replenishment/fulfillment reporting.
- M30/M31: optional forecasting and optimized delivery planning.
- M13: role-specific mobile portal patterns.

## Non-negotiable quality and tests
Enterprise-grade Kanban/dispatch boards, actionable alerts, configurable automation, multi-tenant and partner-level permissions, idempotent requests, atomic stock reservations, immutable movement audit trail, offline sync, delivery evidence and multilingual support. Test: one shop cannot view another's data without authorization; shortage submission generates exactly one task/alert; partial deliveries reconcile; stock cannot be over-allocated; offline retries do not duplicate requests; delivery confirmation updates statuses.

## Questions to validate during pilot
Are shops owned by producer or independent agencies? Do shops report shortages only or continuously track stock? Who approves requests? What are bag sizes/SKUs and units? Who drives deliveries? Is delivery proof/signature needed? What mobile OS and whether app store installation is mandatory? What connectivity/offline constraints?
