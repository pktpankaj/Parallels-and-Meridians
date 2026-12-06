# Industry-Agnostic Distribution, Inventory and Sales

Status: APPROVED REQUIREMENTS — NOT IMPLEMENTED
Date: 2026-12-06

## Customer discovery
- A rice producer with many shops/agencies needs mobile stock-shortage reporting, central notifications, fulfillment to-dos and deliveries.
- A battery company expressed similar needs for distribution and sales management.
These are qualitative customer requests, not signed contracts or validated demand forecasts.

## Product rule
Parallels & Meridians must serve any industry through a configurable shared domain model. Never prefill or hardcode rice, batteries or other industry-specific products into the default experience. Do not fork separate industry applications. Provide optional industry presets, fields, workflows and integrations on top of shared modules. Remain at 40 modules.

## Shared domain and core workflows
- Company-controlled product catalogue: product code/SKU, name, optional barcode, description, category, variants, custom units, conversions and packaging.
- Location/network hierarchy: manufacturers/producers, warehouses, shops, branches, agencies, distributors, dealers, customers and delivery destinations. Support owned branches and independent partners through explicit scoped access and commercial relationships.
- Inventory: stock by SKU/location, movements, opening balances, reorder thresholds, reservations, transfers, shortages, reconciliation, stock counts, and concurrency-safe allocation.
- Distribution: shop/dealer reports shortage or places order through mobile app; producer/distributor receives push/in-app alert and actionable task; approval, allocation, picking, scheduling, dispatch, delivery, partial fulfillment and receipt confirmation.
- Sales: customer/dealer accounts, sales pipeline, quotations, sales orders, customer-specific prices/discounts where authorized, order history, invoices, payment status and sales reporting. Sales orders are explicit domain objects rather than assuming CRM opportunities or invoices alone represent orders.
- Enterprise visual workflows: Kanban order/fulfillment boards, dispatch calendar/map, advanced stock grid, dashboards, configurable triggers/notifications, SLA escalations, role-specific action queues and audit.
- Mobile app mandatory for shop/dealer, sales representative, warehouse, manager and driver roles; offline queue/sync, barcode/QR, push where supported, delivery proof, accessible multilingual UI. Determine whether App Store/Google Play availability is a hard customer requirement; PWA alone may not satisfy it.

## Optional configurable industry extensions
- Batteries: model/compatibility attributes, serial numbers, warranty tracking, returns and exchange/old-battery collection where applicable.
- Food: batch/lot, production and expiry dates, traceability and unit/pack conversions.
- Construction: site-level allocation, contractor requests and project-linked materials.
- Hospitality: property/room/site stock, consumption and replenishment.
- Retail/wholesale: multi-store replenishment, dealer price lists and returns.
- Pharmaceutical and medical distribution: medicine/medical product identifiers, dosage form/strength where applicable, batch/lot and expiry, FEFO, quarantine/returns, recalls, storage and temperature exceptions, authorization checks, and auditable shop-to-distributor fulfillment. Regulated medicine workflows must remain disabled until country-specific legal, licensing, traceability, privacy and distribution requirements are met; do not assume the platform is a certified pharmacy or pharmaceutical GDP system.
These extensions are examples, not mandatory fields for every tenant. Regulated goods require jurisdiction-specific compliance design.

## Existing module mapping
- M03/M04: organization/partner hierarchy, permissions and partner visibility.
- M07: events, notifications, audit, files, tasks and offline sync support.
- M13: employee/mobile role workflows.
- M14: CRM, dealer/customer accounts, sales pipelines and order-related sales views.
- M15: quotes and estimates.
- M17: invoices and payment tracking.
- M18: suppliers, replenishment and purchasing; sales-order lifecycle must be coordinated with M14/M17/M24 rather than conflated with purchase orders.
- M20: dispatch and delivery scheduling.
- M21: mobile delivery execution, proof of delivery and receipt.
- M24: product catalogue, multi-location stock, variants, batch/serial optional extensions, expiry/FEFO, quarantine, recall-linked stock, movements and transfers.
- M26: scoped shop/dealer/customer portal.
- M27: shortage/order alerts, tasks, reminders, escalations and automation.
- M28: relevant commerce, shipping and messaging integrations.
- M29: sales by SKU/dealer/location, stockouts, fulfillment lead times, order-to-delivery and receivables dashboards.
- M30/M31: optional forecasting, replenishment suggestions and delivery optimization.

## Acceptance criteria
1. A tenant can create arbitrary SKUs and units without any rice/battery defaults.
2. An authorized shop/dealer submits a shortage or order from the mobile app; the correct producer/distributor receives exactly one actionable notification/task.
3. Sales order, stock allocation, delivery task, receipt confirmation and invoice status remain linked and auditable.
4. Partial shipment, backorder, returns and stock discrepancies have defined statuses and inventory ledger entries.
5. Owned branches and independent dealers have isolated, relationship-scoped access; no cross-tenant leakage.
6. Battery tenant can enable serial/warranty fields, food tenant can enable lot/expiry fields, and medical/pharmaceutical tenant can enable batch/expiry/recall/authorization controls without affecting unrelated tenants.
7. For regulated medicines, shipment is blocked when authorization, quarantine, recall, expiry or required traceability checks fail; do not claim regulatory certification without evidence.
8. Mobile offline retries do not duplicate orders or movements; permissions, quantity precision and concurrency are tested.

## Pilot validation questions
Clarify whether the battery company's dealers are owned or independent; whether sales representatives enter orders; whether pricing, invoicing, returns, serials/warranty, credit terms, delivery routing and app-store distribution are needed. Do not assume any unconfirmed feature is an explicit customer request.
