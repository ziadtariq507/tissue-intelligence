"""
Tissue Intelligence - Data Ingestion Scripts
Stores historical records from daily automated reports into the SQLite database.

Usage:
    python ingest.py --type pulp --file report.txt
    python ingest.py --type energy --file report.txt
    python ingest.py --type shipping --file report.txt
    python ingest.py --type tissue --file report.txt
    python ingest.py --type ceo --file report.txt

Or call programmatically from the automation workflow.
All extracted data is stored with source attribution. Unparseable sections are stored as raw report content.
"""
import argparse
import re
from datetime import datetime
from sqlalchemy.orm import Session
from models import (
    SessionLocal, PulpPrice, EnergyPrice, ShippingRate,
    Competitor, DailyReport, Alert, Opportunity
)

def get_db():
    return SessionLocal()

def store_daily_report(db: Session, report_type: str, content: str, report_date: datetime = None):
    """Store the full report text for historical reference."""
    report = DailyReport(
        report_type=report_type,
        report_date=report_date or datetime.utcnow(),
        content=content,
        executive_summary=extract_summary(content),
        sources=extract_sources(content)
    )
    db.add(report)
    db.commit()
    return report.id

def extract_summary(content: str) -> str:
    """Pull executive summary or first meaningful paragraphs."""
    lines = content.split('\n')
    summary_lines = []
    capture = False
    for line in lines:
        if any(kw in line.lower() for kw in ['executive summary', 'dashboard', 'conclusion', 'outlook']):
            capture = True
        if capture and line.strip():
            summary_lines.append(line.strip())
        if len(summary_lines) > 12:
            break
    return '\n'.join(summary_lines[:10]) if summary_lines else content[:800]

def extract_sources(content: str) -> str:
    """Extract URLs and source mentions."""
    urls = re.findall(r'https?://[^\s<>"\']+', content)
    return '; '.join(urls[:10]) if urls else None

def ingest_pulp_report(db: Session, content: str, report_date: datetime = None):
    """Extract pulp prices where clearly stated and store them."""
    report_id = store_daily_report(db, "pulp", content, report_date)
    
    # Pattern for price lines: grade, market, price
    # Examples: "BHKP China 520 USD", "NBSK Europe $680/t"
    patterns = [
        r'(BHKP|BEK|BSKP|NBSK|SBSK|UKP)\s+([A-Za-z\s]+?)\s+(\d{3,4}(?:\.\d+)?)\s*(USD|EUR)?',
        r'(BHKP|BEK|NBSK)\s*[|:]\s*([A-Za-z]+)\s*[|:]\s*(\d{3,4})',
    ]
    
    stored = 0
    for pattern in patterns:
        for match in re.finditer(pattern, content, re.IGNORECASE):
            grade = match.group(1).upper()
            market = match.group(2).strip()
            price = float(match.group(3))
            currency = (match.group(4) or "USD").upper() if len(match.groups()) > 3 else "USD"
            
            price_record = PulpPrice(
                grade=grade,
                market=market,
                price_usd=price if currency == "USD" else None,
                price_eur=price if currency == "EUR" else None,
                currency_unit=f"{currency}/metric tonne",
                quote_date=report_date or datetime.utcnow(),
                source=f"Daily Pulp Report (id={report_id})",
                notes="Extracted from automated daily report"
            )
            db.add(price_record)
            stored += 1
    
    if stored:
        db.commit()
        # Generate alert if significant movement could be detected (placeholder logic)
        alert = Alert(
            alert_type="pulp_update",
            severity="info",
            title=f"Pulp prices updated – {stored} records stored",
            message=f"New pulp price data ingested from daily report. Review dashboard for changes.",
            related_data={"report_id": report_id, "records": stored}
        )
        db.add(alert)
        db.commit()
    
    return {"report_id": report_id, "prices_stored": stored}

def ingest_energy_report(db: Session, content: str, report_date: datetime = None):
    report_id = store_daily_report(db, "energy", content, report_date)
    
    # Simple extraction for common energy products
    energy_patterns = [
        (r'Brent.*?(\d{2,3}(?:\.\d+)?)', 'Brent Crude', 'USD/barrel'),
        (r'WTI.*?(\d{2,3}(?:\.\d+)?)', 'WTI', 'USD/barrel'),
        (r'TTF.*?(\d{1,2}(?:\.\d+)?)', 'TTF Gas', 'EUR/MWh'),
        (r'NBP.*?(\d{1,2}(?:\.\d+)?)', 'UK NBP', 'GBP/therm'),
    ]
    
    stored = 0
    for pattern, product, unit in energy_patterns:
        match = re.search(pattern, content, re.IGNORECASE)
        if match:
            price = float(match.group(1))
            record = EnergyPrice(
                product=product,
                market="Global" if "Brent" in product or "WTI" in product else "Europe",
                price=price,
                unit=unit,
                quote_date=report_date or datetime.utcnow(),
                source=f"Daily Energy Report (id={report_id})"
            )
            db.add(record)
            stored += 1
    
    if stored:
        db.commit()
    return {"report_id": report_id, "energy_records": stored}

def ingest_shipping_report(db: Session, content: str, report_date: datetime = None):
    report_id = store_daily_report(db, "shipping", content, report_date)
    
    # Look for route + rate patterns
    route_pattern = r'([A-Za-z\s→>]+(?:UK|Europe))\s*[|:]\s*(\d{3,5})\s*(USD)?'
    stored = 0
    for match in re.finditer(route_pattern, content):
        route = match.group(1).strip()
        rate = float(match.group(2))
        record = ShippingRate(
            route=route,
            container_type="40ft FCL",
            rate_usd=rate,
            quote_date=report_date or datetime.utcnow(),
            source=f"Daily Shipping Report (id={report_id})"
        )
        db.add(record)
        stored += 1
    
    if stored:
        db.commit()
    return {"report_id": report_id, "shipping_records": stored}

def ingest_tissue_report(db: Session, content: str, report_date: datetime = None):
    report_id = store_daily_report(db, "tissue", content, report_date)
    
    # Store any clearly identified competitor mentions for later review
    competitor_keywords = ["Essity", "Kimberly-Clark", "Sofidel", "WEPA", "Georgia-Pacific", "APP", "Vinda", "Hengan"]
    for name in competitor_keywords:
        if name.lower() in content.lower():
            # Check if already exists; if not, create stub
            existing = db.query(Competitor).filter(Competitor.company_name == name).first()
            if not existing:
                comp = Competitor(
                    company_name=name,
                    latest_developments=f"Mentioned in tissue report {report_date or 'today'}. Full details in report id={report_id}",
                    sources=f"Daily Tissue Report"
                )
                db.add(comp)
    
    db.commit()
    return {"report_id": report_id, "status": "stored"}

def ingest_ceo_report(db: Session, content: str, report_date: datetime = None):
    """CEO report is primarily strategic – store full content and extract opportunities/warnings."""
    report_id = store_daily_report(db, "ceo", content, report_date)
    
    # Look for opportunity-related language
    if any(kw in content.lower() for kw in ["opportunity", "private-label", "tender", "distributor", "new customer"]):
        alert = Alert(
            alert_type="opportunity",
            severity="info",
            title="New commercial opportunities identified in CEO report",
            message="Review the Business Opportunities and Early Warnings section in today's CEO intelligence report.",
            related_data={"report_id": report_id}
        )
        db.add(alert)
        db.commit()
    
    return {"report_id": report_id, "status": "stored with opportunity alert"}

def main():
    parser = argparse.ArgumentParser(description="Ingest daily reports into Tissue Intelligence database")
    parser.add_argument("--type", required=True, choices=["pulp", "energy", "shipping", "tissue", "ceo"])
    parser.add_argument("--file", required=True, help="Path to report text file")
    parser.add_argument("--date", help="Report date YYYY-MM-DD (default: today)")
    args = parser.parse_args()
    
    report_date = datetime.strptime(args.date, "%Y-%m-%d") if args.date else datetime.utcnow()
    
    with open(args.file, "r", encoding="utf-8") as f:
        content = f.read()
    
    db = get_db()
    try:
        if args.type == "pulp":
            result = ingest_pulp_report(db, content, report_date)
        elif args.type == "energy":
            result = ingest_energy_report(db, content, report_date)
        elif args.type == "shipping":
            result = ingest_shipping_report(db, content, report_date)
        elif args.type == "tissue":
            result = ingest_tissue_report(db, content, report_date)
        elif args.type == "ceo":
            result = ingest_ceo_report(db, content, report_date)
        
        print(f"Ingestion complete: {result}")
    finally:
        db.close()

if __name__ == "__main__":
    main()