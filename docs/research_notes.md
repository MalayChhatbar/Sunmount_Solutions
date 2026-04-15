# External Research Notes (For Submission Strategy)

## 1) What can be verified about company/event
- Sunmount Solutions Pvt. Ltd. is a recently incorporated company (2023) focused in solar/renewable infra context (as also stated in challenge brief).
- APOGEE AIC is evaluated by company judges on real industry problems, with direct solution submissions and shortlisting format.

## 2) Publicly visible judging pattern signals
Direct Sunmount-specific scoring rubric was not publicly found in open sources.  
Closest reliable pattern from APOGEE and similar company challenges indicates winners are usually selected on:
- Problem-fit and practical utility for company operations.
- Technical feasibility and robustness.
- Clarity of workflow demo and presentation quality.
- Implementation completeness (working prototype + reproducible code + concise documentation).

## 3) Market-proven pattern for this class of problem
Across enterprise inventory systems (e.g., Zoho/Odoo/ERPNext patterns), high-performing solutions consistently use:
- Event-driven stock ledger (every sales/purchase/manufacturing event writes a stock delta record).
- Strict order lifecycle states (quotation -> packing -> dispatch/completed).
- Manufacturing WIP tracked as explicit batch lifecycle with raw/input and output entries.
- Fast list-detail UX + search/filter for operational speed.
- Exportable history and auditability.

## 4) How this repo uses these insights
- Uses stock-ledger-backed inventory mutation.
- Implements explicit stage machine for sales/purchase.
- Implements WIP batch tracking with start/complete lifecycle.
- Adds reproducible run commands, benchmark script, and test suite to strengthen judging confidence.

## Sources used
- BITS Embryo AIC overview: https://embryo.bits-pilani.ac.in/apogee-innovation-challenge
- Unstop-hosted APOGEE challenge example (judging criteria pattern): https://api.unstop.com/competitions/a-case-challenge-sustainable-thermal-solutions-apogee-25-revved-up-rhapsody-bits-1428268
- Sunmount registry details (incorporation recency signal): https://www.tofler.in/sunmount-solutions-private-limited/company/U35105HR2023PTC115908
- ERPNext manufacturing reference: https://docs.frappe.io/erpnext/material_consumption
- Odoo inventory adjustment reference: https://www.odoo.com/documentation/18.0/sv/applications/inventory_and_mrp/barcode/operations/adjustments.html

