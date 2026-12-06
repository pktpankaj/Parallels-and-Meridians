# Infrastructure and Payment Provider Decisions

Status: Approved architectural decisions (not yet implemented)
Date: 2026-12-06

## Locked providers
- Payments and subscription billing: **Stripe**. Use Stripe for subscription checkout, recurring billing, plan changes, payment methods, webhook reconciliation, refunds and relevant payment flows. M06 owns SaaS subscriptions and entitlements; M17 owns customer-facing invoices/payment tracking where applicable; M36 owns separate community membership payments. Do not equate Stripe invoices with the entire application's accounting/invoicing domain.
- Hosting: **OVHcloud** replaces the previously discussed Namecheap Quasar VPS plan. Exact OVHcloud product, region, compute size, database hosting and production topology are not yet selected. Do not assume a particular VPS plan or managed service.
- Source control/CI: private GitHub repository and GitHub Actions.
- Development: Mac with Codex CLI.
- Application stack: Python/Django, DRF, Django Unfold for admin, HTMX/Tailwind, selective React, MySQL 8.4 LTS, Redis/Celery, S3-compatible object storage, external AI APIs, Google OR-Tools, Nginx.
- Mobile: installable PWA initially, with app-store/native delivery based on customer requirements.

## Stripe implementation requirements
- Server-side verification of Stripe webhook signatures, event idempotency, async processing, retry and reconciliation jobs.
- Never store raw payment card details; use Stripe-hosted collection and tokenization.
- Tenant-safe customer/subscription mapping, entitlements, invoices, audit history, currency and tax handling.
- Support Evolve, Elite, Enterprise and custom-priced Eminence; pricing amounts not finalized.
- Keep €250 one-time professional community membership separate from free candidate job applications and employer-paid recruiting services.
- Test success, failure, renewal, cancellation, proration, refunds, webhook reordering and duplicate events.

## OVHcloud implementation requirements
- Infrastructure as documented configuration, secrets management, TLS, network isolation, staging/production separation, off-server backups, restore drills, monitoring, alerts, patching and deployment rollback.
- Size and select OVHcloud infrastructure after capacity estimates and pilot load testing. Do not claim enterprise scale from a single small VPS.
- Prefer portable application services; verify service availability, data residency and contract requirements before production.

## Codex instructions
Treat Stripe and OVHcloud as fixed providers for all future implementation prompts. Do not generate Namecheap-specific deployment instructions or substitute another payment provider without explicit approval. Enterprise workflows, automation, mobile-first operation, multi-tenancy and all 40 modules remain mandatory.
