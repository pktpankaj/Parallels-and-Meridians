# Public Website Domain and Replacement Plan

Status: Approved requirement; no live deployment or deletion performed
Date: 2026-12-07

## Official URLs
- Public website: https://parallels-meridians.com
- SaaS app: https://app.parallels-meridians.com
- Admin and customer/partner portals: protected paths within the app, subject to M04 routing and access controls.

## Replacement decision
The current static HTML public website at parallels-meridians.com is to be replaced by the new premium international Parallels & Meridians public website under M32. The existing HTML site is legacy content, not a foundation that must be preserved in the final design.

## Mandatory safe rollout
1. Inspect and inventory current website content, DNS, SEO URLs, analytics and hosting configuration before any changes.
2. Build the new site independently in staging, with the established brand and five launch languages (FR, EN, ES, IT, DE).
3. Test performance, accessibility, mobile responsiveness, lead capture, SEO metadata, security and links.
4. Back up current HTML website, configuration and assets, and prepare a verified rollback.
5. Launch via controlled web-server/DNS switch with appropriate redirects and monitoring.
6. Delete legacy HTML files only after successful replacement, verification and explicit deployment approval. Do not remove the live site during development.

## Technology and brand
Use the locked Django/HTMX/Tailwind/selective React architecture where suitable, with OVHcloud hosting and Stripe for payment workflows. Brand: Parallels & Meridians, Business Operating System, tagline 'Your People. Your Work. One Platform.' Premium design, international localization, industry-independent positioning. M32 is developed in parallel with platform modules.

## Codex safety
Never interpret this document as permission to delete or overwrite the live website without a tested replacement, backup, rollback and explicit approval for production cutover.
