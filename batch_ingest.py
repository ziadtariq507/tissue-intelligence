"""
Example workflow for connecting daily automations to the database.

In production, each automation (pulp, energy, shipping, tissue, CEO) can:
1. Generate its report
2. Save the report text to a file
3. Call the ingestion script

Or the automation prompt can be extended to also call an internal endpoint once the API is running.
"""
import os
from datetime import datetime
from ingest import (
    ingest_pulp_report, ingest_energy_report, ingest_shipping_report,
    ingest_tissue_report, ingest_ceo_report, get_db
)

def process_latest_reports(reports_dir: str = "./incoming_reports"):
    """
    Scan a directory for new report files and ingest them.
    Expected filenames: pulp_YYYY-MM-DD.txt, energy_YYYY-MM-DD.txt, etc.
    """
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
        print(f"Created {reports_dir} – place daily report files here")
        return
    
    db = get_db()
    processed = 0
    for filename in os.listdir(reports_dir):
        if not filename.endswith(".txt"):
            continue
        filepath = os.path.join(reports_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        report_type = filename.split("_")[0].lower()
        date_str = filename.split("_")[1].replace(".txt", "") if "_" in filename else None
        report_date = datetime.strptime(date_str, "%Y-%m-%d") if date_str else datetime.utcnow()
        
        try:
            if report_type == "pulp":
                result = ingest_pulp_report(db, content, report_date)
            elif report_type == "energy":
                result = ingest_energy_report(db, content, report_date)
            elif report_type == "shipping":
                result = ingest_shipping_report(db, content, report_date)
            elif report_type == "tissue":
                result = ingest_tissue_report(db, content, report_date)
            elif report_type == "ceo":
                result = ingest_ceo_report(db, content, report_date)
            else:
                continue
            print(f"Processed {filename}: {result}")
            # Optionally archive the file
            processed += 1
        except Exception as e:
            print(f"Error processing {filename}: {e}")
    
    db.close()
    print(f"Batch complete – {processed} reports ingested")

if __name__ == "__main__":
    process_latest_reports()