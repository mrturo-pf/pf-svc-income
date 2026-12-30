# Financial rules registry (pf-svc-income)

Status: TEMPLATE, not populated. This registry is NOT yet a reference: until each entry has an owner-supplied value, official source and last-verified date, pf-agt-finance-reviewer cannot return VERIFIED for the rules it lists.

## Scope and how to use this registry

- Purpose: an independent reference that code and seeds are compared against on value, unit, validity period and rounding.
- The owner maintains this registry. Agents never fill values, validity periods, sources or verification dates. Exception, on the explicit request of the owner on 2026-12-30: an agent may enter a labelled draft read from an official page (the label starts with `DRAFT (agent-read from the official source, to be confirmed by the owner)`). A draft is not owner-confirmed: the field counts as unfilled until the owner removes the label, and only the owner sets `Last verified`.
- Every field that needs owner input reads literally `TO BE FILLED BY THE OWNER`. The owner picks the official source for each rule.
- A reviewer verdict means "consistent with this registry as of its last-verified date", not "correct under the law".
- Each entry lists only where the rule is implemented (path and symbol, or table and column). No value is recorded in any location description.
- Pre-filled `Kind` and `Unit` are classifications by an agent, to be confirmed by the owner. A pre-filled `Unit` appears only where the code or documentation location already names it, labelled `as used by the code (to be confirmed by the owner)`.
- The field `Rounding mode used by the code today` records only what an agent read: where `quantize` is called without a mode, the code relies on the implicit default of the decimal context, to be confirmed. The expected mode is the owner's.
- A seed labelled `real or production-like seed, NOT production evidence` shows where such rows live; it is not owner confirmation.
- Related paths (not linked, because they are outside this repository): `.agents/shared/domain-triggers.md` and `.agents/roles/pf-agt-finance-reviewer.md` in `pf-base`.
- A location marked `location to be confirmed` could not be verified when this template was written.
- Each group starts with a status line so that an empty section cannot be mistaken for a reference.
- Notes of the form `no quantize call located` describe the code as of the last reading and are not evidence. The lists in this file are candidates and do not state completeness: a rule that is absent from this registry cannot be VERIFIED.
- The `Unit` field should also state the conversion direction where the rule converts (CLP to UF, UF to CLP, and so on); the owner adds it there or in `Notes`.

Per-rule template (every entry below uses these fields, in this order):

- Concept
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period)
- Value (single value, or table or series: the owner states the row set and its key)
- Unit
- Validity (from / to)
- Quantum
- Rounding mode (expected, owner)
- Rounding mode used by the code today (as read, to be confirmed)
- Rounding point in the chain (where the rule rounds relative to sums: owner states)
- Date basis (which date selects the row or the UF/UTM value: owner states)
- Cap or threshold base
- Official source (name and kind)
- Source URL or reference
- Last verified (date)
- Production source (code, seed, or reference API; owner confirms)
- Implemented in
- Seed or table rows
- Production evidence (owner-confirmed, date)
- Notes

## Contributions and caps

Status: TEMPLATE, entries empty

<!-- The per-entry field lists repeat by design (registry template); excluded from the jscpd duplication check. -->
<!-- jscpd:ignore-start -->

### Monthly contribution cap rows

- Concept: Monthly contribution cap per cap type
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): cap (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): 2026: pension_health cap 90.0 UF (2025: 87.8 UF); unemployment cap 135.2 UF (2025: 131.9 UF). Row key: cap type and year. Only 2026 and 2025 are covered; rows for earlier years are not sourced.
- Unit: as used by the code (to be confirmed by the owner): UF (column `value_uf`)
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the 2026 values apply from the contributions for February 2026 remunerations and the page says they hold for the whole of 2026; the page does not state which cap applies to January 2026 remunerations, and the 2025 values are given only as the previous year, without dates.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: DRAFT (agent-read from the official source, to be confirmed by the owner): monthly taxable remuneration (the SP release speaks of the taxable caps, topes imponibles; the owner confirms the exact base).
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Pensiones (SP), regulator press release titled as the definitive taxable caps for 2026, dated 10 February 2026 (cites article 16 of Decreto Ley 3.500 for pensions and health and article 6 of Ley 19.728 for unemployment insurance)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www71.spensiones.cl/portal/institucional/594/w3-article-16921.html
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/contribution_calculator.py` `ContributionCalculator._capped_base`; table `INC_CNTRB_CAP` (columns `cap_type`, `valid_from`, `valid_to`, `value_uf`); ORM model `ContributionCapModel` in `src/payroll/infrastructure/db/models/reference_data.py`; check script `pf-db` `db/checks/contribution_caps.sql`
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_CNTRB_CAP"` (the only source of cap rows, per the comment in that file)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: `pf-db` `db/checks/contribution_caps.sql` holds a SECOND COPY of the cap rows (an expected list typed separately from the seed), so the seed and the check script can disagree. The owner confirms which one is authoritative. DRAFT (agent-read from the official source, to be confirmed by the owner): the SP page says the caps are adjusted every year when the Real Remuneration Index (INE) shows a positive change between November of the year before last and November of the previous year (2.5 percent for 2026), and kept unchanged when the change is negative. A web search summary (not read as a page) suggested a different January 2026 unemployment figure; the page read does not mention one, and the owner checks whether a January figure applies.

### Contribution cap per cap type

- Concept: Cap type selection: one cap type shared by pension and health, and one cap type for unemployment
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): cap (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): two caps: one shared by pensions, health and work-accident insurance (90.0 UF in 2026) and one for unemployment insurance (135.2 UF in 2026), per the SP release.
- Unit: as used by the code (to be confirmed by the owner): UF
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the 2026 values apply from the contributions for February 2026 remunerations and the page says they hold for the whole of 2026; the page does not state which cap applies to January 2026 remunerations, and the 2025 values are given only as the previous year, without dates.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: DRAFT (agent-read from the official source, to be confirmed by the owner): monthly taxable remuneration (the SP release speaks of the taxable caps, topes imponibles; the owner confirms the exact base).
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Pensiones (SP), regulator press release titled as the definitive taxable caps for 2026, dated 10 February 2026 (cites article 16 of Decreto Ley 3.500 for pensions and health and article 6 of Ley 19.728 for unemployment insurance)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www71.spensiones.cl/portal/institucional/594/w3-article-16921.html
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `ContributionCapType` in `src/payroll/infrastructure/db/models/reference_data.py` (cap types `pension_health` and `unemployment`, the same two values as the enum `contribution_cap_type` in the schema DDL of `pf-db`); `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.pension` and `ContributionCalculator.health` (one cap passed in), `ContributionCalculator.unemployment` (separate cap through `_capped_base`); selection of `context.cap` and `context.unemployment_cap` in `src/payroll/application/services/contribution_computation.py` `ContributionComputationService`
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_CNTRB_CAP"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The code has two cap types: `pension_health`, shared by pension and health, and `unemployment`. The owner decides whether this split is a rule and states the cap per contribution.

### Cap converted to CLP

- Concept: Cap in CLP derived from the cap row and the UF value
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): cap (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: as used by the code (to be confirmed by the owner): CLP
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): DRAFT (agent-read from the official source, to be confirmed by the owner): for the unemployment-insurance cap the SP page says the cap in UF is considered at the last day of the month before the payment; the page does not define payment (contribution payment or salary payment). The pages read give no UF date for the 90 UF cap of pensions and health.
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Pensiones (SP), page Cotizantes of the unemployment insurance section (regulator information page; no date on the page)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www71.spensiones.cl/portal/institucional/594/w3-propertyvalue-9902.html
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/contribution_calculator.py` `ContributionCalculator._capped_base` (`cap_clp`, quantized with `quantize_clp`)
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The UF value date rule is in the section Periods, rates and indices.

### Mandatory pension rate per institution

- Concept: Mandatory pension contribution rate of each pension institution
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rate (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): the page states a worker contribution of 10 percent of monthly taxable remuneration with a 90 UF cap, plus a monthly commission per institution on taxable remuneration: Capital 1.44, Cuprum 1.44, Habitat 1.27, Modelo 0.58, Planvital 1.16, Provida 1.45, Uno 0.46 percent. Row key: institution.
- Unit: as used by the code (to be confirmed by the owner): fraction
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the page presents the commissions as those the administrators "actualmente cobran" (charge at present); only AFP Uno has a start date (1 October 2025); no date or end date for the 10 percent rate was found in the part of the page read.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: DRAFT (agent-read from the official source, to be confirmed by the owner): monthly taxable remuneration up to 90 UF (the page says the cap is adjusted every year by the Real Remuneration Index).
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Pensiones (SP), page Sistema de AFP (regulator information page; no publication date was found in the part of the page read)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www71.spensiones.cl/portal/institucional/594/w3-propertyvalue-9897.html
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_PENS_INST` column `mandatory_rate`; ORM column default for `mandatory_rate` in `PensionInstitutionModel` in `src/payroll/infrastructure/db/models/reference_data.py` (a second location of the rate); `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.pension`
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_PENS_INST"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The ORM column default is a code-side value of the rate; the owner states whether it is a rule or only a fallback. DRAFT (agent-read from the official source, to be confirmed by the owner): the page separates the 10 percent from the commission; whether `mandatory_rate` holds the 10 percent alone or the 10 percent plus the commission is for the owner to state.

### Mandatory health rate per institution

- Concept: Mandatory health contribution rate of each health institution
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rate (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): 7 percent: the FONASA o Isapre page says dependent workers must allocate 7 percent of their gross salary (sueldo bruto) to a health insurer, and the Exceso de cotizacion page speaks of 7 percent of taxable remuneration with the 90 UF cap and a legal maximum of 6.3 UF per month. The list of health institutions was not read.
- Unit: as used by the code (to be confirmed by the owner): fraction
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the Exceso de cotizacion page ties the 90 UF cap and the 6.3 UF maximum to contributions "devengadas desde febrero de 2026 en adelante" (accrued from February 2026 onward); no date for the 7 percent rate was found on the pages.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: DRAFT (agent-read from the official source, to be confirmed by the owner): monthly taxable remuneration up to 90 UF (page wording: set by the Superintendencia de Pensiones).
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Salud, pages FONASA o Isapre and Exceso de cotizacion (regulator information pages; no dates, no law or article cited)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.superdesalud.gob.cl/orientacion-en-salud/fonasa-o-isapre/ and https://www.superdesalud.gob.cl/tax-temas-de-orientacion/exceso-de-cotizacion-4015/
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_HLTH_INST` column `mandatory_rate`; ORM column default for `mandatory_rate` in `HealthInstitutionModel` in `src/payroll/infrastructure/db/models/reference_data.py` (a second location of the rate); `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.health`
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_HLTH_INST"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The ORM column default is a code-side value of the rate; the owner states whether it is a rule or only a fallback. DRAFT (agent-read from the official source, to be confirmed by the owner): the second page also uses 87.8 UF and 6.146 UF in other sentences, next to the 90 UF cap it states, and does not reconcile them.

### Additional pension rate per plan

- Concept: Additional pension contribution rate of a pension plan
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rate (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: as used by the code (to be confirmed by the owner): fraction
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_PENS_PLAN` column `additional_rate`; ORM column default for `additional_rate` in `PensionPlanModel` in `src/payroll/infrastructure/db/models/reference_data.py` (a second location of the rate); `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.pension`
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "INC_PENS_PLAN"`; `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_PENS_PLAN"` (column `additional_rate`)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Plans are per-user data; the seed rows are not production evidence.

### Contracted health plan price

- Concept: Contracted price of a health plan
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): plan (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: as used by the code (to be confirmed by the owner): UF (column `contracted_uf`)
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_HLTH_PLAN` column `contracted_uf`; ORM column default for `contracted_uf` in `HealthPlanModel` in `src/payroll/infrastructure/db/models/reference_data.py`; `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.health`; `src/payroll/domain/health_plan_proration.py` `prorated_contracted_uf`
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "INC_HLTH_PLAN"`; `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_HLTH_PLAN"` (column `contracted_uf`)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Plans are per-user data; the seed rows are not production evidence.

### Isapre additional amount rule

- Concept: Additional health amount applies only when the contracted plan costs more than the legal base
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): the FONASA o Isapre page says that when the plan costs more than the mandatory contribution the member pays an additional cost, and describes no further mechanics or formula; the case of a plan cheaper than the legal contribution is not defined on the pages read.
- Unit: as used by the code (to be confirmed by the owner): CLP
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Salud, pages FONASA o Isapre and Exceso de cotizacion (regulator information pages; no dates, no law or article cited)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.superdesalud.gob.cl/orientacion-en-salud/fonasa-o-isapre/ and https://www.superdesalud.gob.cl/tax-temas-de-orientacion/exceso-de-cotizacion-4015/
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.health` (branch on the Isapre institution kind and a positive contracted amount); `src/payroll/domain/health_plan_proration.py` `prorated_additional_amount_clp` (excess of the contracted amount over the base, floored at zero per sub-period)
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule and states how the excess is defined and prorated. The additional amount is quantized after proration; the owner states where rounding applies.

### Base contribution computation

- Concept: Computation of the base on which pension contributions are calculated
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.pension_base`
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule and, if so, how to describe it.

### Unemployment-insurance employee and employer rates

- Concept: Unemployment-insurance rates for employee and employer
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rate (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): indefinite contract: worker 0.6 percent (to the individual account), employer 2.4 percent (1.6 percent individual account plus 0.8 percent solidarity fund); fixed-term or per-work contract: employer 3.0 percent (2.8 percent individual account plus 0.2 percent solidarity fund), the page states no worker share; domestic-service contract: employer 3.0 percent (2.2 percent plus 0.8 percent) and a further 1.11 percent to the severance savings account, the page states no worker share. On the 11-year rule the page says only that, after that period, the reader (the page is addressed to employers; the payer reading is an agent inference) must keep paying 0.8 percent of taxable income to the solidarity fund while the contract is in force; the page says nothing explicit about the individual-account part. The employer totals are sums of the components listed on the page, computed by an agent; the page gives percentages and the code stores fractions.
- Unit: as used by the code (to be confirmed by the owner): fraction
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the page names 2026 for the cap and gives no date for the rates; no end date stated.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: DRAFT (agent-read from the official source, to be confirmed by the owner): monthly taxable remuneration up to 135.2 UF in 2026 (page wording).
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): AFC Chile (Sociedad Administradora de Fondos de Cesantia de Chile), employer information page; the administrator of the unemployment insurance, not the law text: the page cites no article
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.afc.cl/empleadores/esta-formando-una-empresa/cotizaciones-cuanto-y-como-debo-pagar/
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.unemployment` (rates hard-coded as literals in the method, selected by a branch)
- Seed or table rows: none (no seed or table rows; the literals live in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule. The branch that selects each rate has its own entry.

### Unemployment rate branch by contract kind

- Concept: Unemployment rates selected by employment contract kind
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): key: contract kind. Indefinite: worker 0.6, employer 2.4 percent. Fixed-term or per-work: employer 3.0 percent, worker share not stated by the page. The page also lists a domestic-service kind, which the code does not handle.
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): same as the unemployment-insurance entry: 2026 named for the cap, rates undated.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): AFC Chile (Sociedad Administradora de Fondos de Cesantia de Chile), employer information page; the administrator of the unemployment insurance, not the law text: the page cites no article
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.afc.cl/empleadores/esta-formando-una-empresa/cotizaciones-cuanto-y-como-debo-pagar/
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/contribution_calculator.py` `ContributionCalculator.unemployment` (branches on `EmploymentContractKind`: indefinite and fixed-term; any other kind raises `UnsupportedEmploymentContractKindError`); contract kind data in table `INC_EMP_CONT` column `is_indefinite`
- Seed or table rows: `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_EMP_CONT"` (column `is_indefinite`)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule and states the contract kinds and the treatment of each.

### Complementary-insurance cost

- Concept: Cost of a complementary-insurance plan
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): plan (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/complementary_insurance.py` `calculate_complementary_insurance_cost` (branches on the plan cost type: fixed in CLP, fixed in UF, variable percentage); table `INC_COMP_PLAN` columns `cost_type`, `cost_value`; ORM model `ComplementaryInsurancePlanModel` in `src/payroll/infrastructure/db/models/reference_data.py`
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "INC_COMP_PLAN"`; `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_COMP_PLAN"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Rounding mode not passed explicitly. The function quantizes with literal quanta, not through `quantizers.py`: a literal quantum in the code at `calculate_complementary_insurance_cost` in the fixed-UF branch and another in the percentage branch; the owner states the quantum of each.

## Tax brackets

Status: TEMPLATE, entries empty

### Income tax brackets

- Concept: Income tax brackets applied to the taxable base
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): bracket (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): standard monthly table, income in UTM multiples (derived by an agent from the SII pesos table by dividing by the UTM implied by the exempt limit; the SII page states only pesos and the 13.5 UTM exemption): up to 13.5 UTM exempt; 13.5 to 30 UTM factor 0.04 rebate 0.54 UTM; 30 to 50 factor 0.08 rebate 1.74; 50 to 70 factor 0.135 rebate 4.49; 70 to 90 factor 0.23 rebate 11.14; 90 to 120 factor 0.304 rebate 17.80; 120 to 310 factor 0.35 rebate 23.32; over 310 factor 0.40 rebate 38.82. Maximum effective rate per bracket as printed: 2.20, 4.52, 7.09, 10.62, 15.57, 27.48 percent. The December 2026 and January 2026 peso tables both divide to exactly these multiples. The page also has fortnightly, weekly and daily tables, not read here.
- Unit: as used by the code (to be confirmed by the owner): UTM
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the SII publishes one table per month in pesos; January 2026 (exempt up to 941,638.50 pesos) and December 2026 (exempt up to 982,827 pesos) were read, other months were not. The UTM multiples were identical in both months.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: DRAFT (agent-read from the official source, to be confirmed by the owner): monthly net taxable income (the page header reads renta liquida imponible); the page states the tax applies to income above 13.5 UTM per month.
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Servicio de Impuestos Internos (SII), page Impuesto Unico de Segunda Categoria 2026, standard monthly table; the page cites no article or circular
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.sii.cl/valores_y_fechas/impuesto_2da_categoria/impuesto2026.htm
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/tax_calculator.py` `ChileanTaxCalculator.income_tax`; `src/payroll/application/use_cases/compute_income_tax.py` (computes the taxable base and its UTM amount before the bracket lookup, duplicating the calculator: a second location of the tax-base computation); table `REF_TAX_BRCKT` (owned by `pf-svc-reference`, read through its HTTP API only); `pf-svc-reference` routes `GET /income-tax-brackets`, `GET /income-tax-brackets/list`, `POST /income-tax-brackets/refresh` (see its `docs/api.md`)
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "REF_TAX_BRCKT"`; production rows are owned by `pf-svc-reference`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The taxable base is computed in two places (calculator and use case); the owner confirms both follow the same rule. Production bracket derivation in `pf-svc-reference`: `src/rates/infrastructure/rate_providers/official_providers.py` derives the UTM value from the CLP limit of the first bracket and an exempt-limit constant (`_MONTHLY_EXEMPT_LIMIT_UTM`), then converts the limits and rebates of the other brackets with its own quantize helper (`_quantize_bracket_utm`, literal quantum `_BRACKET_UTM_QUANT`); the owner states the source of that constant and the quantum. `pf-svc-reference` `src/rates/domain/income_tax_bracket.py` validates the bounds of the marginal rate on each bracket (the code comment states the accepted range). DRAFT (agent-read from the official source, to be confirmed by the owner): the SII page UTM, UTA, IPC 2026 lists UTM 72.802 for December 2026 and 69.751 for January 2026, the UTM values derived in the first batch from the exempt limit of each month of the income tax table (divided by 13.5, a constant the SII UTM page does not state); source https://www.sii.cl/valores_y_fechas/utm/utm2026.htm.

### Tax-deductible concepts

- Concept: Payroll concepts deducted from the taxable base
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/shared/constants.py` `INCOME_TAX_DEDUCTIBLE_CONCEPT_CODES` (built from `MANDATORY_DECLARED_CONTRIBUTION_CONCEPT_CODES` and `UNEMPLOYMENT_INSURANCE_CONCEPT_CODE`); also used in `src/payroll/infrastructure/db/repositories/payroll_repository_commands.py` `_get_deductible_amount_clp`
- Seed or table rows: none (no seed or table rows; the set lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides the kind and whether the set of concepts is a rule.

### Payroll concept taxability

- Concept: Which payroll concepts count as taxable income
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_PAY_CONCEPT` column `is_taxable`; ORM column default for `is_taxable` in `PayrollConceptModel` in `src/payroll/infrastructure/db/models/reference_data.py`; `src/payroll/infrastructure/db/repositories/payroll_repository_commands.py` `_get_taxable_income_clp` (sums income concepts flagged taxable)
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_PAY_CONCEPT"` (column `is_taxable`)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether the taxable flag per concept is a rule and states the source for each concept.

## Employer and insurance plans

Status: TEMPLATE, entries empty

### Pension institutions

- Concept: Catalog of pension institutions
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): catalog (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): seven AFPs are listed with a commission on the SP page: Capital, Cuprum, Habitat, Modelo, Planvital, Provida, Uno. No codes or active flags were found in the part of the page read; `code` and `is_active` are for the owner.
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Pensiones (SP), page Sistema de AFP (regulator information page; no publication date was found in the part of the page read)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www71.spensiones.cl/portal/institucional/594/w3-propertyvalue-9897.html
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_PENS_INST` (columns `code`, `name`, `mandatory_rate`, `is_active`)
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_PENS_INST"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The rate column is covered by the entry Mandatory pension rate per institution.

### Health institutions

- Concept: Catalog of health institutions
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): catalog (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `INC_HLTH_INST` (columns `code`, `name`, `kind`, `mandatory_rate`, `is_active`)
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "INC_HLTH_INST"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The rate column is covered by the entry Mandatory health rate per institution.

### Complementary-insurance providers and plans

- Concept: Catalog of complementary-insurance providers and plan types
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): catalog (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: tables `INC_COMP_PROV` and `INC_COMP_PLAN`
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "INC_COMP_PROV"` and `INSERT INTO "INC_COMP_PLAN"`; `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_COMP_PROV"` and `INSERT INTO "INC_COMP_PLAN"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The cost computation is covered by the entry Complementary-insurance cost.

### Contribution ratio threshold

- Concept: Threshold on the ratio of a declared contribution to gross income
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: as used by the code (to be confirmed by the owner): percent
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/application/services/complementary_insurance_validation.py` `ComplementaryInsuranceValidationService._validate_deduction_chain` (literal in the ratio comparison)
- Seed or table rows: none (no seed or table rows; the literal lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule or a tolerance.

## Rounding, tolerances and units

Status: TEMPLATE, entries empty

### CLP quantum

- Concept: Quantum used for CLP amounts
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rounding (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): whole pesos, quantum 1
- Unit: as used by the code (to be confirmed by the owner): CLP
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): 1 (whole pesos)
- Rounding mode (expected, owner): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): round half up (decimal ROUND_HALF_UP, half away from zero); to be checked against a real payslip with a .5 case.
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, which is half to even (agent reading; a search of the repository found no change of the decimal context and no rounding mode passed to a quantize call; to be confirmed by the owner)
- Rounding point in the chain (where the rule rounds relative to sums: owner states): OWNER DECISION 2026-12-30 (decided by the owner on options an agent put to them; DECIDED, NOT YET IMPLEMENTED in the code; not checked against an official source): round once, at the end of each computation chain, in the contribution amounts (pension and health) and in the income tax; the cap in CLP is used exact, not rounded before it is multiplied by the rate. The code today rounds at each step (see Notes).
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/income/domain/quantizers.py` `quantize_clp` (literal quantum in the code at constant `_CLP_QUANT`); `pf-svc-reference` `src/rates/domain/quantizers.py` `quantize_clp` (a second location, constant `_CLP_QUANT`); `src/payroll/interfaces/api/routes/payroll.py` `_to_money_int` (a caller of `quantize_clp`, then `int`); `to_integral_value()` is called only in the `MoneyCLP` serializer of that module (JSON serialization), a separate place
- Seed or table rows: none (no seed or table rows; the quantum lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The quantize calls pass no explicit rounding mode, so the owner states the expected mode. `src/payroll/domain/quantizers.py` only re-exports these functions. `_to_money_int` goes through `quantize_clp`; the `MoneyCLP` serializer calls `to_integral_value()` instead, with no explicit mode. Unconfirmed: a code comment next to the serializer names a rounding mode; the effective default of the decimal context was not confirmed. The owner states the expected mode for each place. OPEN for the owner: the same CLP quantum exists in `pf-svc-reference`; which location governs is undecided. Agent reading of the code, not an owner decision (to be confirmed): the code rounds at each step, not only at the end: the capped base in CLP is rounded before it is multiplied by the rate (`src/payroll/domain/contribution_calculator.py`), and the income tax rounds the taxable base in UTM, the tax in UTM and the tax in CLP (`src/payroll/domain/tax_calculator.py`). The owner decided the rounding point on 2026-12-30 (see the Rounding point field). Agent calculation, not an owner decision (2026-12-30, from the SII daily UF pages for 2025 and 2026, not run against production data): with a contribution base equal to the cap in CLP (cap in UF times the UF of the last day of the month, rounded to whole pesos), the two rounding modes give different pension amounts in no month of 2025 or of January to November 2026, and in one month, December 2026: a base of 3,751,065 at 10 percent is exactly 375,106.50, so half to even gives 375,106 and half up gives 375,107; the health amount (7 percent) and the additional pension amount (1.16 percent) do not differ in any month. The pension amount is also an exact tie in October 2025, December 2025 and March 2026, but both modes give the same result there because the integer part is odd. Pending test case for the owner: the pension amount declared on the December 2026 payslip (375,106 agrees with the Python default, half to even, which applies because no decimal context change and no rounding mode passed to a quantize call was found in the source; 375,107 means the expected mode is half up and the code needs an explicit mode). Assumptions: base equal to the cap, last day of the month as the UF date (the UF date rule is open), 87.8 UF for 2025 and January 2026 and 90.0 UF from February 2026 as drafted in this registry, the same additional rate in every month. A taxable base below the cap is a whole-peso amount and ties at 10 percent whenever it ends in 5; no such period was checked. The investigation HIST-010 states that `quantize_clp` uses half up; it did not verify this (its example is not a tie) and the code passes no mode. OPEN for the owner: the decision names the pension and health amounts and the income tax; the capped-base helper is also used by the unemployment-insurance computation, which the decision does not state. Agent calculation, not an owner decision (2026-12-30, same sources and assumptions as the calculation above, recomputed with the exact cap decided the same day, that is the cap in UF times the UF of the last day of the month, not rounded): the amounts themselves change slightly, but the months in which the two rounding modes differ do not: they still differ in no month of 2025 and, in 2026, only in December (exact cap 3,751,065.000; 10 percent is 375,106.50), so the December 2026 pension amount stays the pending test case. OPEN for the owner (ambiguities a coder could misread in the rounding point decision): (1) whether the single rounding of the contribution chain comes after each concept amount or after sums, and that the health additional amount in UF is converted to CLP before it; (2) for the income tax chain, whether the rebate subtraction and the UTM-to-CLP conversion come before the rounding, and whether the taxable base uses the rounded or the unrounded contribution amounts.

### UTM quantum

- Concept: Quantum used for UTM amounts
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rounding (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): six decimals of UTM, applied to the taxable base converted to UTM before the bracket lookup and to the tax in UTM after the rebate
- Unit: as used by the code (to be confirmed by the owner): UTM
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): 0.000001 (six decimals)
- Rounding mode (expected, owner): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): round half up (decimal ROUND_HALF_UP, half away from zero); to be checked against a real payslip with a .5 case.
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, which is half to even (agent reading; a search of the repository found no change of the decimal context and no rounding mode passed to a quantize call; to be confirmed by the owner)
- Rounding point in the chain (where the rule rounds relative to sums: owner states): OWNER DECISION 2026-12-30 (decided by the owner on options an agent put to them; DECIDED, NOT YET IMPLEMENTED in the code; not checked against an official source): round once, at the end of the income tax chain: the bracket lookup uses the taxable base in UTM unrounded, and the tax is rounded once, in CLP, at the end. The code today rounds the base in UTM, the tax in UTM and the tax in CLP (see Notes).
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/income/domain/quantizers.py` `quantize_utm` (constant `_UTM_QUANT`); `pf-svc-reference` `src/rates/domain/quantizers.py` `quantize_utm` (a second location, constant `_UTM_QUANT`)
- Seed or table rows: none (no seed or table rows; the quantum lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The quantize calls pass no explicit rounding mode, so the owner states the expected mode. Agent reading of the code, not an owner decision (to be confirmed): the code rounds at each step, not only at the end: the capped base in CLP is rounded before it is multiplied by the rate (`src/payroll/domain/contribution_calculator.py`), and the income tax rounds the taxable base in UTM, the tax in UTM and the tax in CLP (`src/payroll/domain/tax_calculator.py`). The owner decided the rounding point on 2026-12-30 (see the Rounding point field). Consequence of the rounding point decision of 2026-12-30: the six-decimal UTM quantum would no longer be used in the income tax chain; the Value above describes today's code. OPEN for the owner: whether this entry stays or is retired when the code changes.

### Percent quantum

- Concept: Quantum used for percent amounts
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rounding (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): two decimals, used for the percent change computations
- Unit: as used by the code (to be confirmed by the owner): percent
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): 0.01 (two decimals)
- Rounding mode (expected, owner): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): round half up (decimal ROUND_HALF_UP, half away from zero); to be checked against a real payslip with a .5 case.
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, which is half to even (agent reading; a search of the repository found no change of the decimal context and no rounding mode passed to a quantize call; to be confirmed by the owner)
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/income/domain/quantizers.py` `quantize_percent` (constant `_PERCENT_QUANT`)
- Seed or table rows: none (no seed or table rows; the quantum lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The quantize calls pass no explicit rounding mode, so the owner states the expected mode. Not covered by the rounding point decision of 2026-12-30, whose scope is the contribution amounts and the income tax; the rounding point of this entry stays with the owner.

### Currency quantum

- Concept: Quantum used for generic currency amounts
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): rounding (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): two decimals for non-CLP currency and index amounts
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): 0.01 (two decimals)
- Rounding mode (expected, owner): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): round half up (decimal ROUND_HALF_UP, half away from zero); to be checked against a real payslip with a .5 case.
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, which is half to even (agent reading; a search of the repository found no change of the decimal context and no rounding mode passed to a quantize call; to be confirmed by the owner)
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/income/domain/quantizers.py` `quantize_currency_amount` (constant `_CURRENCY_QUANT`)
- Seed or table rows: none (no seed or table rows; the quantum lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The quantize calls pass no explicit rounding mode, so the owner states the expected mode. OPEN for the owner: the complementary-insurance percent-of-salary cost is quantized to two decimals while the CLP quantum is whole pesos; whether that result is in pesos was not checked. Agent finding: other literals also round amounts: `src/payroll/domain/complementary_insurance.py` quantizes a fixed-UF cost to whole units and a percent-of-salary cost to two decimals, and `payroll_repository_shared.py` has a separate quantum of 0.01 on CLP amounts; none is the named quantum. Not covered by the rounding point decision of 2026-12-30, whose scope is the contribution amounts and the income tax; the rounding point of this entry stays with the owner.

### Reconciliation tolerance

- Concept: Tolerance when comparing declared and calculated totals
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): tolerance (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): OWNER DECISION 2026-12-30 (decided by the owner on options an agent put to them; DECIDED, NOT YET IMPLEMENTED in the code; not checked against an official source): 1 CLP, for the comparison of declared and calculated pension base, pension additional, health base, health additional in UF and the complementary-insurance total (the compared amounts are in CLP); supersedes the acceptance of one shared constant of 150 CLP made earlier the same day. The code still uses one shared constant of 150 CLP. A difference of exactly the tolerance is accepted by today's code.
- Unit: as used by the code (to be confirmed by the owner): CLP (constant name `RECONCILIATION_TOLERANCE_CLP`)
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/shared/constants.py` `RECONCILIATION_TOLERANCE_CLP`; used in `src/payroll/application/services/complementary_insurance_validation.py` `ComplementaryInsuranceValidationService.validate`, in `src/payroll/application/services/contribution_computation.py` (`_exceeds_tolerance`), in `src/payroll/application/dto.py` (default of `tolerance_clp` in the complementary-insurance audit DTO) and in `src/payroll/infrastructure/db/repositories/payroll_repository_shared.py` (net-pay reconciliation message)
- Seed or table rows: none (no seed or table rows; the constant lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The code comment on the constant ties its figure to the investigation of one period and states that every reconciliation check sharing the constant becomes less sensitive. The owner decides whether one shared tolerance is the rule or a tolerance per check applies. OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): the figure 150 keeps two causes under one constant (rounding noise and one known unexplained period gap, see the code comment); accepted as is, and the owner may later split it. OWNER DECISION 2026-12-30 (decided by the owner; NOT YET IMPLEMENTED): the owner split the 150 CLP constant, so the sentence above that accepts it as is is superseded; the net-pay warning has its own value (see the entry Net-pay tolerance). Consequence to know: with 1 CLP for the health additional amount, the 133 CLP gap of February 2025 (plan enrollment date unknown, see the code comment on the constant) would be reported as a mismatch instead of being absorbed. OPEN for the owner: whether a difference exactly equal to the tolerance is accepted (today's code accepts it; with 1 CLP, an inclusive comparison absorbs a one-peso difference between half to even and half up, so the check could not detect a rounding mode error). The report of February 2025 after the change is expected, not a regression.

### Net-pay tolerance

- Concept: Tolerance when comparing calculated and declared net pay
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): tolerance (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): OWNER DECISION 2026-12-30 (decided by the owner on options an agent put to them; DECIDED, NOT YET IMPLEMENTED in the code; not checked against an official source): 2 CLP for the net-pay warning of the payroll repository (the declared net pay against the period summary net pay, a sum of several rounded concepts); supersedes the acceptance of 150 CLP made earlier the same day. The code still uses 150 CLP. A difference of exactly the tolerance is accepted by today's code.
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/application/services/complementary_insurance_validation.py` `ComplementaryInsuranceValidationService._validate_deduction_chain` (literal in the deduction-chain check); `src/payroll/infrastructure/db/repositories/payroll_repository_shared.py` (the comparison of the declared net pay with the period summary net pay through `net_pay_difference_clp` against `RECONCILIATION_TOLERANCE_CLP`)
- Seed or table rows: none (no seed or table rows; the literal lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Rule or tolerance? The owner decides. One comparison uses a literal inside the validation service and the other uses the named constant `RECONCILIATION_TOLERANCE_CLP`; whether the two coincide is not stated here, and the owner states which applies. Agent finding, NOT part of the owner decision (rewritten 2026-12-30 after tracing where each figure comes from in the code): the two comparisons are different checks. (1) The net-pay warning of the payroll repository compares the declared net pay with the net pay of the period summary view (the sum of the period's income items minus the sum of its discount items, as stored), and only once the computed contribution and income-tax concepts exist; before that it reports that the reconciliation will happen later; a difference of exactly 150 CLP is accepted. (2) The deduction chain in the complementary-insurance validation service compares gross income minus total discounts with the net pay, all three read from the same row of that summary view, with a literal of 1 CLP (a difference above 1 is reported); the view derives the net pay as that same subtraction, so this check does not use the declared net pay and, as read, cannot differ unless the view columns disagree; this was read, not tested. OPEN for the owner: whether both checks are intended, and whether the second one is meant to compare something else, such as the declared net pay. OWNER DECISION 2026-12-30 (decided by the owner; NOT YET IMPLEMENTED): one net-pay check is kept, the warning against the declared net pay; the 1 CLP deduction-chain check is to be removed as redundant. This closes the OPEN question above. The function that holds the 1 CLP check also holds the 15 percent contribution ratio check (entry Contribution ratio threshold), which the decision of 2026-12-30 does not touch; the same question about a difference exactly equal to the tolerance applies to the 2 CLP value.

### Rate units

- Concept: Catalog of rate units
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): catalog (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `REF_RATE_UNIT` (columns `code`, `name`, `is_fiat`, `unit_kind`); documented in `docs/database.md`
- Seed or table rows: `pf-db` `db/02_seed_base.sql`, `INSERT INTO "REF_RATE_UNIT"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: none

## Periods, rates and indices

Status: TEMPLATE, entries empty

### Exchange and unit rate values

- Concept: Daily rate values per currency or unit code
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): index (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): the SII UF page shows daily UF values with two decimals (samples as printed: 1 January 2026 39.731,79; 31 January 2026 39.706,07; 1 December 2026 41.446,78; 31 December 2026 41.678,50); the SII UTM page shows monthly UTM and UTA values, said by its intro to be expressed in pesos (UTM January 2026 69.751 and December 2026 72.802; the page defines the UTA as the UTM multiplied by 12, printed 837.012 and 873.624). The row key is for the owner to state. Other currencies were not read.
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): the UF page lists daily values from 1 January to 31 December 2026 and the UTM page lists the months of 2026.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Servicio de Impuestos Internos (SII), pages UF 2026 and UTM, UTA, IPC 2026; the UF page does not define the UF, does not say who sets it and states no legal basis; the UTM page only expands the acronym and states no legal basis or setter; another candidate source for the UF, the Banco Central, was not read (its page returned no content and its methodology PDF was unreadable).
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.sii.cl/valores_y_fechas/uf/uf2026.htm and https://www.sii.cl/valores_y_fechas/utm/utm2026.htm
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `REF_RATE_VALUE` (owned by `pf-svc-reference`, read through its HTTP API only); `pf-svc-reference` routes `GET /exchange-rates`, `GET /exchange-rates/value`, `POST /exchange-rates/values`, `POST /exchange-rates/refresh` (see its `docs/api.md`); nearest-prior-date fallback in `pf-svc-reference`: `src/rates/application/use_cases/get_exchange_rate_value.py`, `src/rates/application/use_cases/export_exchange_rates_csv.py`, the shared helper `lookup_nearest_prior_cached_value` in `src/rates/application/use_cases/_bulk_rate_resolution_shared.py`, and `src/rates/infrastructure/db/repositories/market_data_repository.py`
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "REF_RATE_VALUE"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Date basis: when no value exists for the requested date, the code falls back to a prior date within a bounded lookback window (constant in `pf-svc-reference` `src/rates/shared/constants.py`). The owner states whether this fallback is a rule, the date basis and the window. DRAFT (agent-read from the official source, to be confirmed by the owner): the SII UTM page values match the UTM implied by the exempt limit of the SII monthly income tax table (72.802 for December 2026, 69.751 for January 2026); the UF page has no footnote and no definition.

### Economic indices

- Concept: Monthly economic index values
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): index (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): the SII page UTM, UTA, IPC 2026 shows the consumer price index (IPC) monthly as a value in points (the page says the INE recalculated it on annual base 2023=100 from January 2024) and as monthly, accumulated and twelve-month percentage variations; January 2026: 109,71 points, 0,4 monthly, 0,4 accumulated, 2,8 twelve-month; the December 2026 cells are blank on the page. Only the January and December rows were reported to the drafter; the other months are on the page. Which indices the registry must cover is for the owner to state.
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): DRAFT (agent-read from the official source, to be confirmed by the owner): monthly values for the months of 2026 as published; the December 2026 row is empty on the page.
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Servicio de Impuestos Internos (SII) page UTM, UTA, IPC 2026, which says the monthly variation is the one officially published by the Instituto Nacional de Estadisticas (INE) and that the INE recalculated the IPC (footnotes 3 and 6); the INE site itself was not read.
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www.sii.cl/valores_y_fechas/utm/utm2026.htm (the page points to ine.cl for the series from December 2009)
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: table `REF_ECON_INDEX` (owned by `pf-svc-reference`, read through its HTTP API only); `pf-svc-reference` routes `GET /economic-indices`, `GET /economic-indices/value`, `POST /economic-indices/values`, `POST /economic-indices/refresh` (see its `docs/api.md`)
- Seed or table rows: `pf-db` `db/03_seed_test.sql` (test seed only), `INSERT INTO "REF_ECON_INDEX"`
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: none

### Deflation

- Concept: Deflation of an amount using an economic index
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): index (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): 1 (whole pesos, through the CLP quantum)
- Rounding mode (expected, owner): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): round half up (decimal ROUND_HALF_UP, half away from zero); to be checked against a real payslip with a .5 case.
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, which is half to even (agent reading; a search of the repository found no change of the decimal context and no rounding mode passed to a quantize call; to be confirmed by the owner)
- Rounding point in the chain (where the rule rounds relative to sums: owner states): OWNER DECISION 2026-12-30 (proposed by an agent from the code and accepted by the owner; not checked against an official source): once, after multiplying by the target index and dividing by the source index, to whole pesos (as the code does today).
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/income/domain/deflation.py` `DeflationCalculator.deflate_amount` (quantizes through `quantize_clp`); `src/payroll/domain/deflation.py` re-exports it
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Rounding mode not passed explicitly: the rounding happens once, after the multiplication and division.

### UF date rule

- Concept: Which date's UF value applies to payroll contribution calculations
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): period (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): DRAFT (agent-read from the official source, to be confirmed by the owner): for the unemployment-insurance cap the SP page says the cap in UF is considered at the last day of the month before the payment; the page does not define payment (contribution payment or salary payment). The pages read give no UF date for the 90 UF cap of pensions and health.
- Unit: as used by the code (to be confirmed by the owner): UF
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): DRAFT (agent-read from the official source, to be confirmed by the owner): for the unemployment-insurance cap the SP page says the cap in UF is considered at the last day of the month before the payment; the page does not define payment (contribution payment or salary payment). The pages read give no UF date for the 90 UF cap of pensions and health.
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): DRAFT (agent-read from the official source, to be confirmed by the owner): Superintendencia de Pensiones (SP), page Cotizantes of the unemployment insurance section (regulator information page; no date on the page)
- Source URL or reference: DRAFT (agent-read from the official source, to be confirmed by the owner): https://www71.spensiones.cl/portal/institucional/594/w3-propertyvalue-9902.html
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/application/services/exchange_rates.py` `resolve_month_end_uf_exchange_rate` (resolves the UF rate for the last day of the month of the payment date through `last_day_of_month` in `src/payroll/shared/dates.py`; it accepts a caller-supplied `provided_value` that, when present, is returned by `resolve_required_exchange_rate` instead of the date rule); callers: `src/payroll/application/services/contribution_computation.py` `ContributionComputationService` (cap and plan pricing both receive that value) and `src/payroll/application/use_cases/compute_unemployment_insurance.py`; documented in `docs/payroll-workflow.md`, section "Import format", the bullet on UF-valued contribution calculations
- Seed or table rows: none (no seed or table rows)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The documentation says the last day of the remuneration month; the code uses the last day of the month of the payment date (`last_day_of_month` of the payment date). These coincide only when the payment falls in the remuneration month. The owner decides which is the rule. A caller-supplied value overrides the date rule (see Implemented in). DRAFT (agent-read from the official source, to be confirmed by the owner): the SP wording (last day of the month before the payment) is a third reading next to the two above, the remuneration month and the month of the payment date; the owner decides which date is the rule.

### Day proration basis

- Concept: Basis for prorating health plan amounts by days
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): period (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/domain/health_plan_proration.py` `prorated_contracted_uf`, `prorated_additional_amount_clp`
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: A rule that needs an entry: the owner states the proration basis.

### Worked-days salary normalization basis

- Concept: Normalization of worked days to a fixed day basis
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): period (classification by an agent, to be confirmed by the owner)
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): no quantize call located for this rule; to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/interfaces/api/routes/payroll.py` `_compute_increase` and `_compute_net_pay_clp_today` (salary base divided by worked days, scaled to the fixed day basis); `src/payroll/infrastructure/db/repositories/payroll_repository_shared.py` (projection of gross income to the fixed day basis when worked days are fewer than the basis)
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule and states the basis. The same normalization appears in more than one place.

### Net-increase and projection computation

- Concept: Projection of predicted net pay and the net increase step
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: TO BE FILLED BY THE OWNER
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/infrastructure/db/repositories/payroll_repository_shared.py` (constant `_NET_INC_QUANT`, constant `_NO_INCREASE_PCT`, `PredictedNetPayBaseline` construction, and the step that scales the scalable portion by the monthly ratio and quantizes the increase with `quantize_percent`)
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Rounding mode not passed explicitly: the net-increase quantum is a literal constant in this module, not from `quantizers.py`. The owner decides whether the no-increase percent and the monthly ratio are rules. The same module extrapolates the cycle ratio of the IPC index (`_extrapolate_cycle_ratio`, `_apply_ipc_step`): from a trailing window of IPC values it derives a monthly ratio and raises it to a power set by the employer increase frequency and the months elapsed since the last increase; the owner decides whether the window, the exponent and the multiplication of the real ratio are rules.

### Percent-change computations

- Concept: Percentage variation of salary base against the preceding period
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: as used by the code (to be confirmed by the owner): percent
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): implicit default of the decimal context, to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/interfaces/api/routes/payroll.py` `_compute_increase` (quantized with `quantize_percent`) and `_compute_net_pay_clp_today` (quantized with `quantize_clp`)
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: Rounding mode not passed explicitly. The owner decides whether this is a rule or a display computation.

### Complementary-insurance variance percentage

- Concept: Variance percentage between calculated and declared complementary-insurance totals
- Kind (cap | rate | bracket | plan | catalog | rounding | tolerance | index | period): TO BE FILLED BY THE OWNER
- Value (single value, or table or series: the owner states the row set and its key): TO BE FILLED BY THE OWNER
- Unit: as used by the code (to be confirmed by the owner): percent
- Validity (from / to): TO BE FILLED BY THE OWNER
- Quantum: TO BE FILLED BY THE OWNER
- Rounding mode (expected, owner): TO BE FILLED BY THE OWNER
- Rounding mode used by the code today (as read, to be confirmed): not applicable (formatted for display, no quantize call); to be confirmed
- Rounding point in the chain (where the rule rounds relative to sums: owner states): TO BE FILLED BY THE OWNER
- Date basis (which date selects the row or the UF/UTM value: owner states): TO BE FILLED BY THE OWNER
- Cap or threshold base: TO BE FILLED BY THE OWNER
- Official source (name and kind): TO BE FILLED BY THE OWNER
- Source URL or reference: TO BE FILLED BY THE OWNER
- Last verified (date): TO BE FILLED BY THE OWNER
- Production source (code, seed, or reference API; owner confirms): TO BE FILLED BY THE OWNER
- Implemented in: `src/payroll/application/services/complementary_insurance_validation.py` `ComplementaryInsuranceValidationService._build_cost_discrepancy_warnings` (variance percentage in the warning text, formatted with a literal format)
- Seed or table rows: none (no seed or table rows; the computation lives in code)
- Production evidence (owner-confirmed, date): TO BE FILLED BY THE OWNER
- Notes: The owner decides whether this is a rule or only message text.

<!-- jscpd:ignore-end -->

## Rules not yet covered

Status: TEMPLATE, entries empty

Candidates found in the code that were not turned into an entry, each with its location and why. The owner may add more:

- `src/payroll/infrastructure/db/repositories/payroll_repository_shared.py` `_convert_to_currency` (quantizes with `quantize_currency_amount` after dividing a CLP amount by a rate): a currency conversion; the owner decides whether it is a unit conversion rule and which quantum applies.
- `src/payroll/infrastructure/db/repositories/payroll_repository_commands.py` quantize calls: none located in this file when read by an agent (location to be confirmed); its sums by concept are covered by the entries Payroll concept taxability and Tax-deductible concepts.
- `src/payroll/infrastructure/importers/xlsx_importer.py` `expected_net_pay_clp` accumulation in the net-pay validation (sums income and subtracts discounts per concept map) and its exact-equality check: an import validation with no tolerance; the owner decides whether it is a rule.
- `src/payroll/interfaces/api/routes/payroll.py` `MoneyCLP` serializer (calls `to_integral_value()`) and `_to_money_int` (calls `quantize_clp`): two separate serialization places for CLP amounts; noted under CLP quantum, listed here because they are presentation rules, not computations. The owner decides each separately.
- `src/payroll/infrastructure/importers/xlsx_importer.py` (two checks that compare a value with its `to_integral_value()` to reject non-integral amounts): import validation, not rounding; the owner decides whether it is a rule.
- Source-read candidate, not found in the code: employer pension contribution and SIS (agent-read from the SP page Sistema de AFP, https://www71.spensiones.cl/portal/institucional/594/w3-propertyvalue-9897.html; whether the code models either was not checked): from the remunerations of August 2026 the page says employers declare and pay a contribution of 3.5 percent of taxable remuneration (0.1 to the AFP account, 0.9 to the CRP, an acronym the page does not expand in the text read, and 2.5 to the Seguro Social Previsional), while another bullet of the same page, citing Ley 21.735, says it starts at 1 percent and rises over nine years to 7 percent; the page does not reconcile the two. The page also says the SIS rate is 1.79 percent of taxable remuneration since November 2026, stated for employers and for independent and voluntary affiliates; for dependent workers the SIS part of the additional contribution is charged to the employer, except for workers receiving the subsidio previsional. The owner decides whether payroll must model them.
- Migrations of `pf-db` alembic versions that seed financial data were not scanned (to be done by the owner or a later review).
- `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_EMPLOYER"`: employer rows (per-user data); no financial rule identified, listed for the owner.
- `pf-db` `db/04_seed_real.sql` (real or production-like seed, NOT production evidence), `INSERT INTO "INC_PAY_PDF_TEMPLATE"` and `INSERT INTO "INC_PAY_PDF_TEMPLATE_FIELD"`: PDF import templates; no financial rule identified.
