# Find open federal grant opportunities by keyword, in Python

Search Grants.gov for open and forecasted funding opportunities by keyword, agency and eligibility, and get one flat table: opportunity number, title, agency, close date, days until close, award floor and ceiling, estimated total funding, expected number of awards, eligible applicants and a link. The script prints the opportunities that close soonest and writes everything to a CSV.

```
$ python grant_opportunities.py --keyword cybersecurity
5 grant opportunities -> grant_opportunities.csv

  closes 2027-04-05 (146 days)  NSF  26-503
       Artificial Intelligence and Cybersecurity Education Innovation and Scholarship for Service (CyberAI   | ceiling $2,500,000
  closes 2027-06-22 (224 days)  DOD-DARPA-IPTO  HR001126S0011
       Information Processing Techniques Office Office-Wide  | ceiling n/a
  closes 2030-01-22 (1169 days)  DOD-WHS  HQ003425NFOEASD03
       Department of War Cyber Service Academy (DoW CSA)  | ceiling $20,000,000
  closes 2030-10-14 (1434 days)  DOE-ID  DE-FOA-0002265
       University Nuclear Leadership Program– Scholarship and Fellowship Support  | ceiling $3,000,000

1 opportunities have no close date listed (forecasted or rolling).
```
(Real actor rows from a "cybersecurity" search on 10 November 2026, replayed through this script by the offline test in `tests/`. The sample file [`examples/sample_rows.json`](examples/sample_rows.json) keeps 5 of the 60 rows that run returned, one per agency plus one forecasted opportunity. `daysUntilClose` is counted from the day the row was collected, so on a fresh run the numbers will be smaller.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [Federal Grants and Contracts](https://apify.com/transparent_meteorite/federal-grants-contracts?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Is there a free way?

Yes. [Grants.gov](https://www.grants.gov/search-grants) search is free, it has saved searches with email alerts, and it offers a public API. If you want alerts for one keyword, a Grants.gov saved search is the simplest answer.

The actor is for when you want the results as data: several keywords merged and de-duplicated, the detail fields (award ceiling and floor, number of awards, eligible applicants) filled in from a second request per opportunity, a days-until-close column, and a schedule that feeds a spreadsheet or CRM. The same actor can also list past contract and grant awards from USAspending; this script uses the open-opportunities mode only.

Typical uses: nonprofits, universities, startups and grant writers watching for new funding in their field, and consultants building pipelines of deadlines for clients.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/federal-grant-opportunities-python
cd federal-grant-opportunities-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python grant_opportunities.py --keyword cybersecurity
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `--keyword` | One search per keyword, results merged and de-duplicated | none (newest opportunities) |
| `--status` | `posted` (open now) and/or `forecasted` (announced in advance) | both |
| `--agency` | Grants.gov agency codes, e.g. `HHS NSF DOE USDA` | all |
| `--eligibility` | Grants.gov eligibility codes, e.g. `12` = nonprofits with 501(c)(3), `06` = public universities | all |
| `--closing-within` | Only opportunities closing within N days (drops ones with no close date) |  |
| `--max` | Maximum rows for the run (you pay per row) | `50` |
| `--show` | Opportunities to print | `10` |
| `--csv` | Output path | `grant_opportunities.csv` |

The flags map to the actor's `keywords`, `opportunityStatuses`, `agencies`, `eligibilityCodes`, `closingWithinDays` and `maxItems` inputs, with `mode` set to `openOpportunities` and `includeDetails` on.

## Output columns

`closeDate, daysUntilClose, opportunityNumber, title, agency, agencyCode, status, postedDate, amountFloor, amountCeiling, estimatedFunding, numberOfAwards, fundingInstruments, fundingCategories, eligibleApplicants, assistanceListings, matchedKeyword, url`

List fields are joined with ` | `. Grants.gov text can contain HTML entities such as `&ndash;`; the printed summary unescapes them, the CSV keeps the raw text.

## Limits

- A keyword search matches Grants.gov's own search, which includes long-running program announcements. In the 60-row "cybersecurity" sample run, 43 rows came from NIH (`HHS-NIH11`), many of them broad research announcements; add `--agency` or a narrower keyword to focus.
- Forecasted opportunities often have no close date yet (8 of the 60 sample rows).
- Award ceiling and floor are what the notice lists; many notices leave them blank (32 of the 60 sample rows had no ceiling).
- Always confirm the deadline and eligibility on the Grants.gov page before you apply.

## Cost

The actor is pay per result: each row delivered is charged, plus a small actor-start charge per run, and rows that are filtered out are not charged. Small runs fit in the monthly credit of the Apify free plan. Check the actor's Pricing tab for the current rate; it is lower on paid Apify plans.

## Tests

`python -m unittest discover -s tests -v` runs the script against a fake Apify client that returns the real rows in `examples/sample_rows.json`. It checks both the apify-client 1.x/2.x and 3.x return types, that every input field sent exists in the actor's input schema, and that every CSV column exists in the rows. It does not call Apify.

## Related

- [Federal Grants and Contracts on Apify](https://apify.com/transparent_meteorite/federal-grants-contracts?fpr=rnmakg)
- [NIH Research Grants Awarded Tracker](https://apify.com/transparent_meteorite/nih-research-grants-awarded?fpr=rnmakg): NIH grants already awarded, by year, state or institute. Python script: [nih-grants-awarded-python](https://github.com/Mamoo85/nih-grants-awarded-python)
- Tutorial: [Find open federal grant opportunities by keyword with Python](https://mamoo85.github.io/open-data-actors/articles/find-federal-grant-opportunities-python.html)

Questions or a field you need? Open an issue here.
