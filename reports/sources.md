# Sources and methodology

## Source
All figures come from the U.S. Securities and Exchange Commission (SEC) EDGAR XBRL "company facts" interface (https://data.sec.gov/api/xbrl/companyfacts/), which republishes the structured data that companies file in their Form 10-K and Form 10-Q reports. Company details (exchange, fiscal year end, filer status) come from the SEC company submissions interface (https://data.sec.gov/submissions/). The industry code (SIC) comes from the SEC Financial Statement Data Sets (https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets), filings posted in 2026 Q2 and Q3. The text criterion uses the main document of each company's latest Form 10-K on sec.gov. The data was retrieved on 2026-10-10 and refreshed on 2026-11-15 (company facts and submissions). These are real company filings, not synthetic data.

## Licence and attribution
The SEC states on its Privacy Information page (Website Dissemination, https://www.sec.gov/privacy): "Information presented on sec.gov is considered public information and may be copied or further distributed by users of the web site without the SEC’s permission. Please consider appropriate citation to the SEC as the source." The Financial Statement Data Sets page adds this disclaimer: "we cannot guarantee the accuracy of the data sets" and "they are not a substitute for such filings". The SEC page does not call the data public domain, so this dataset carries the Kaggle licence "Other" and credits the SEC as the source. This dataset is not affiliated with or approved by the SEC.

How to cite: U.S. Securities and Exchange Commission, EDGAR XBRL company facts and Financial Statement Data Sets (https://www.sec.gov/), retrieved 2026-11-15.

## Company list
A company is included if all of these hold, computed from SEC data:
1. SIC code 7370, 7371, 7372, 7373 or 7374 on a Form 10-K or 10-Q in the SEC Financial Statement Data Sets for 2026 Q2 or Q3.
2. It reports in US dollars under US-GAAP and its latest fiscal year (ending 2025-06-01 or later) has revenue from 100 million to 100 billion US dollars.
3. The word "subscription" appears at least 20 times in the main document of its latest Form 10-K.
4. Evidence of contracted recurring revenue: a total remaining performance obligation reported for at least 8 distinct period ends, or "subscription" appears at least 50 times in that Form 10-K.
5. It is not on the exclusion list in EXCLUSIONS.md (19 companies that pass rules 1 to 4 but whose core business the numeric rule does not show to be subscription software).
The values behind rules 3 and 4 are in companies.csv, so you can apply stricter or looser thresholds. The rule is mechanical and is not a classification of every company as SaaS: it excludes some software companies that do not meet the thresholds (for example Paycom and Paylocity under rule 3, Microsoft and Alphabet under rules 2 and 3). Industry code, exchange, fiscal year end and filer status in companies.csv are the SEC's current values and are not restated for earlier years.

## Quarter derivation
- Duration values (revenue, expenses, operating income, cash flow items, share-based compensation) for Q1 to Q3 come from the 3-month value when the Form 10-Q reports one. Where the filing reports only year-to-date amounts (cash flow items always), the quarter is the year-to-date amount minus the previous year-to-date amount.
- Q4 is never reported by itself. Q4 is the fiscal year amount (Form 10-K) minus the nine-month year-to-date amount (Form 10-Q for Q3). The fiscal year amount is taken from the earliest Form 10-K filed on or after the filing that contains the nine-month amount, so both amounts come from the same reporting basis. If the nine-month amount is missing, the sum of Q1 to Q3 is subtracted.
- A derived quarterly value of an expense or cash spending item that comes out negative is left blank, because those items cannot be negative (14 quarterly values; 1 annual value is also left blank for the same reason).
- Balances (rpo_usd, deferred_revenue_current_usd) are point-in-time values at the period end. Q4 balances come from the Form 10-K balance sheet.
- A value is matched to a quarter when its end date is within 7 days of the quarter end taken from the company's revenue values.
- Quarters are labelled by position in the fiscal year. fiscal_year is the calendar year in which the fiscal year ends, so a fiscal year ending 2027-01-31 is 2027.
- For each reporting period the latest filed value is used for Q1 to Q3, so values are as last reported and can differ from the first announcement.
- quarters_sum_matches_annual is false where the four quarterly revenue values do not reproduce the annual value, for example where a later filing recast some periods. It is false in 32 quarterly rows (8 company-years: BILL 2026, BLKB 2023, BLND 2023, CCC 2022, EVCM 2023, GWRE 2018, OSPN 2018, SKIL 2026). Rounding differences of up to a few thousand dollars are not flagged.

## Trailing four quarters (fundamentals_ttm.csv)
Each row sums the four most recent consecutive quarters ending on period_end (consecutive means each quarter ends 78 to 105 days after the previous one). A sum is blank when any of the four values is blank. Balance columns (rpo_usd, deferred_revenue_current_usd) are the values at period_end. No ratios or growth rates are included.

## Calendar quarter alignment
Fiscal quarters of different companies end on different dates. calendar_quarter_end is the calendar quarter end closest to period_end, and days_from_calendar_quarter_end is the signed number of days between them. This is an approximation for comparing companies, not a restatement: in this dataset about 66% of quarters end within 7 days of a calendar quarter end and the largest gap is 34 days (companies with a fiscal year ending in January, April or July end about a month away). Revenue and costs are not rescaled.

## Reporting concepts used (first available wins, per period)
- revenue_usd: RevenueFromContractWithCustomerExcludingAssessedTax, RevenueFromContractWithCustomerIncludingAssessedTax, Revenues, SalesRevenueServicesNet, SalesRevenueNet
- gross_profit_usd: GrossProfit
- cost_of_revenue_usd: CostOfRevenue, CostOfGoodsAndServicesSold, CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization
- sales_and_marketing_expense_usd: SellingAndMarketingExpense
- research_and_development_expense_usd: ResearchAndDevelopmentExpense, ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost
- general_and_administrative_expense_usd: GeneralAndAdministrativeExpense
- operating_income_usd: OperatingIncomeLoss
- operating_cash_flow_usd: NetCashProvidedByUsedInOperatingActivities, then NetCashProvidedByUsedInOperatingActivitiesContinuingOperations
- capex_ppe_usd: PaymentsToAcquirePropertyPlantAndEquipment, then PaymentsToAcquireProductiveAssets
- capitalized_software_usd: PaymentsToDevelopSoftware, then PaymentsForSoftware
- share_based_compensation_usd: ShareBasedCompensation, then AllocatedShareBasedCompensationExpense
- rpo_usd: RevenueRemainingPerformanceObligation (company total)
- deferred_revenue_current_usd: ContractWithCustomerLiabilityCurrent, then DeferredRevenueCurrent
Only values that apply to the whole company are used.

## Company-specific differences
- Revenue concept other than the default RevenueFromContractWithCustomerExcludingAssessedTax: ADBE, DH and WEAV use Revenues in some or all periods; CCC, CRWD, OOMA, OSPN and VRNS use RevenueFromContractWithCustomerIncludingAssessedTax in some or all periods. OSPN and WEAV change concept between years (see revenue_xbrl_tag on each row).
- No company total for remaining performance obligations in the structured data (reported only by segment or in text): DOCS, EXFY, HUCK, NTNX, RPD, SKIL, VEEV. WDAY reports a total in only 2 filings. AGYS, APPF, CMRC, FIG, NTSK, SAIL, VERX and WEAV report one for fewer than 8 quarters.
- No gross profit total: APPF, EVCM, HSTM, MANH, SKIL, WDAY. No cost of revenue total: GTM, WDAY.
- No separate sales and marketing line: TDC. No separate research and development line: ADBE, TYL. No separate general and administrative line: HSTM, TDC. AGYS, EGHT, RAMP, TDC and TYL report a combined selling, general and administrative line for some periods; it is not used, so the separate lines stay blank for those periods.
- Operating income is empty for AMPL in 20 quarters where the concept is not used.
- BILL changed an accounting principle in fiscal 2027 Q1 and retrospectively adjusted the prior-year quarter: fiscal 2026 Q1 revenue is 314,450 thousand as adjusted in the 10-Q for the quarter ended 2026-09-30 (395,741 thousand as previously reported). BILL fiscal 2026 Q2 to Q4 are as originally reported, so quarters_sum_matches_annual is false for BILL 2026; compare BILL quarters within the same basis.
- capitalized_software_usd is reported by only some companies; blank is not zero.
- NTSK has a short history (7 quarterly rows).

## Checks run
- Revenue of 322 company-quarters (fiscal Q1 to Q3 reported in the 2026 Q2 and Q3 postings of the SEC Financial Statement Data Sets) compared with this dataset: 321 match exactly. Operating income: 319 of 320. Sales and marketing: 318 of 318. Research and development: 316 of 316. General and administrative: 311 of 312. Cost of revenue: 293 of 294. The differences are at NABL and ALKT.
- Annual values compared with the Form 10-K values in those postings (revenue, operating income, operating cash flow, share-based compensation, sales and marketing, research and development, general and administrative, 51 to 54 companies each): all match exactly.
- No duplicate (company, fiscal year, fiscal period) keys. All values are in US dollars.

## Refresh of 2026-11-15
- Company facts for all 91 companies were downloaded again from https://data.sec.gov/api/xbrl/companyfacts/ on 2026-11-15 and every file was rebuilt with the same rules. Before the refresh, the same code run on the 2026-10-10 download reproduced the previous version cell for cell.
- 55 companies added the quarter ending 2026-09-30 from Form 10-Q filings dated 2026-10-20 to 2026-11-12 (+55 quarterly rows to 2,698, +55 trailing-four-quarter rows to 2,414; annual rows unchanged at 681).
- Earlier rows that changed because a newer filing reported different comparative amounts: BILL 2026 Q1 (accounting principle change, see above), APPN 2025 Q3 and Q4, BLZE 2025 Q3 and Q4, EXFY 2025 Q3 and Q4, NABL 2025 Q3 deferred revenue, KLTR 2025 Q4 cost of revenue (1,000 dollars), plus four cells newly filled (AMPL 2025 Q3 operating income, DOCS 2026 Q2 capital expenditure, KLTR 2025 Q3 and Q4 capitalized software).
- Spot check against the Form 10-Q documents for the quarter ended 2026-09-30 on sec.gov: quarterly revenue and operating income match the filed statements for NOW (revenue 4,106 million), DDOG (1,197,090 thousand), HUBS (947,565 thousand), NET (782,513 thousand), TEAM (1,772,150 thousand), BILL (353,774 thousand) and APPN (234,632 thousand); RPO matches the filed amount for NOW, DDOG, HUBS, NET, TEAM and APPN. BILL fiscal 2026 Q1 revenue of 314,450 thousand matches the adjusted comparative in BILL's 10-Q.
