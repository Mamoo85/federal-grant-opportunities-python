"""Find open federal grant opportunities (Grants.gov) by keyword from Python and export them to CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python grant_opportunities.py --keyword cybersecurity
    python grant_opportunities.py --keyword "rural broadband" "telehealth" --closing-within 60
    python grant_opportunities.py --keyword "mental health" --agency HHS --eligibility 12

Each row is one open or forecasted opportunity with its number, agency, close
date, days until close, award floor and ceiling, expected number of awards,
eligible applicants and a link. Prints the opportunities closing soonest and
writes every row to a CSV.
"""
import argparse
import csv
import html
import os
import sys

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/federal-grants-contracts"
CSV_FIELDS = [
    "closeDate", "daysUntilClose", "opportunityNumber", "title", "agency", "agencyCode", "status",
    "postedDate", "amountFloor", "amountCeiling", "estimatedFunding", "numberOfAwards",
    "fundingInstruments", "fundingCategories", "eligibleApplicants", "assistanceListings",
    "matchedKeyword", "url",
]
def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def flat(value):
    if isinstance(value, list):
        return " | ".join(str(v) for v in value)
    return value


def write_csv(path: str, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: flat(r.get(k)) for k in CSV_FIELDS})


def get_token() -> str:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # non-ASCII names on a Windows console
    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")
    return token



def money(v):
    return f"${v:,.0f}" if isinstance(v, (int, float)) else "n/a"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--keyword", nargs="+", default=[], help="one search per keyword, results merged")
    p.add_argument("--status", nargs="+", default=["posted", "forecasted"], choices=["posted", "forecasted"])
    p.add_argument("--agency", nargs="+", default=[], help="Grants.gov agency codes, e.g. HHS NSF DOE USDA")
    p.add_argument("--eligibility", nargs="+", default=[],
                   help="Grants.gov eligibility codes, e.g. 12 = nonprofits with 501(c)(3)")
    p.add_argument("--closing-within", type=int, help="only opportunities closing within N days")
    p.add_argument("--max", type=int, default=50, help="maximum rows for the run (you pay per row)")
    p.add_argument("--show", type=int, default=10, help="opportunities to print")
    p.add_argument("--csv", default="grant_opportunities.csv")
    a = p.parse_args()
    token = get_token()

    run_input = {
        "mode": "openOpportunities",
        "keywords": a.keyword,
        "opportunityStatuses": a.status,
        "agencies": a.agency,
        "eligibilityCodes": a.eligibility,
        "includeDetails": True,
        "maxItems": a.max,
    }
    if a.closing_within:
        run_input["closingWithinDays"] = a.closing_within

    opps = run_actor(token, run_input)
    write_csv(a.csv, opps)
    print(f"{len(opps)} grant opportunities -> {a.csv}\n")

    dated = [r for r in opps if r.get("daysUntilClose") is not None]
    for r in sorted(dated, key=lambda r: r["daysUntilClose"])[:a.show]:
        print(f"  closes {r.get('closeDate')} ({r['daysUntilClose']} days)  {r.get('agencyCode')}  {r.get('opportunityNumber')}")
        print(f"       {html.unescape(r.get('title') or '')[:100]}  | ceiling {money(r.get('amountCeiling'))}")
    rolling = len(opps) - len(dated)
    if rolling:
        print(f"\n{rolling} opportunities have no close date listed (forecasted or rolling).")


if __name__ == "__main__":
    main()
