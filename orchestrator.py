import json
from config import SUB_AREAS, COMPANIES
import data_store
from agents.research_agent import fetch_news, fetch_arxiv
from agents.synthesis_agent import synthesize
from agents.stock_fetcher import fetch_stock_price
from agents.analysis_agent import score_company

def _clear_pipeline_rows():
    """Remove transient rows so re-runs stay idempotent (seeds are re-inserted below)."""
    conn = data_store.get_db_connection()
    cursor = conn.cursor()
    for table in ("signals", "stock_snapshots", "news_items"):
        cursor.execute(f"DELETE FROM {table}")
    conn.commit()
    conn.close()


def run_pipeline():
    """Runs the full data ingestion and analysis pipeline."""
    print("--- Starting Pipeline ---")

    # Initialize DB
    data_store.init_db()
    _clear_pipeline_rows()
    
    # Ensure sub_areas and companies are in the DB
    for area in SUB_AREAS:
        data_store.insert_sub_area(area['id'], area['name'], area['description'], db_path=data_store.DB_PATH)
        
        # Get companies for this area
        area_companies = COMPANIES.get(area['id'], [])
        for company in area_companies:
            data_store.insert_company(company['ticker'], area['id'], company['name'], db_path=data_store.DB_PATH)

    print("✅ Database initialized and seeded with config data.")

    for area in SUB_AREAS:
        area_id = area['id']
        area_name = area['name']
        print(f"\n--- Processing Sub-Area: {area_name} ({area_id}) ---")
        
        # 1. Fetch News (Task 4)
        news_items_raw = fetch_news(area_name)
        print(f"📰 Fetched {len(news_items_raw)} news items for {area_name}")
        
        # 2. Fetch Research (Task 5)
        arxiv_items_raw = fetch_arxiv(area_name)
        print(f"📄 Fetched {len(arxiv_items_raw)} arXiv papers for {area_name}")
        
        # Combine raw items for synthesis
        combined_raw = news_items_raw + arxiv_items_raw
        
        # 3. Synthesize (Task 6)
        # Map company names to tickers for tagging
        company_map = {c['name']: c['ticker'] for c in COMPANIES.get(area_id, [])}
        synthesize(combined_raw, area_id, company_map)
        print(f"🔄 Synthesized {len(combined_raw)} items for {area_name}")
        
        # 4. Process Companies (Fetch Stock + Score)
        area_companies = COMPANIES.get(area_id, [])
        for company in area_companies:
            ticker = company['ticker']
            print(f"\nProcessing Company: {company['name']} ({ticker})")
            
            # Fetch Stock (Task 3)
            stock_data = fetch_stock_price(ticker)
            if stock_data:
                data_store.insert_stock_snapshot(
                    ticker, 
                    stock_data.get('price'), 
                    stock_data.get('fetched_at'), 
                    stock_data.get('source_name'), 
                    stock_data.get('is_mock', True)
                )
                print(f"📈 Stock Snapshot: {stock_data.get('price')}")
            
            # Score against the news items tagged to this company by synthesis.
            # Read them back from the DB (they were persisted with company_id) so the
            # scorer sees exactly what synthesis decided was relevant.
            relevant_news = [
                item for item in data_store.get_news_items()
                if item.get('company_id') == ticker
            ]
            if not relevant_news:
                # Fallback: use area-wide news if no items were tagged to this company.
                relevant_news = [
                    item for item in data_store.get_news_items()
                    if item.get('sub_area_id') == area_id
                ][:3]

            # Score (Task 7)
            signal = score_company(ticker, relevant_news, stock_data)
            
            # Write Signal
            data_store.insert_signal(
                signal['company_id'],
                signal['momentum'],
                signal['attention_score'],
                signal['risk_indicators'],
                signal['explanation'],
                signal['source_url'],
                signal['generated_at']
            )
            print(f"🎯 Signal Generated: {json.dumps(signal, indent=2)}")

    print("\n--- Pipeline Complete ---")

    # Verification step (counts)
    print("\n📊 Final Database Counts:")
    print(f"Sub-Areas: {len(data_store.get_sub_areas())}")
    print(f"Companies: {len(data_store.get_companies())}")
    print(f"News Items: {len(data_store.get_news_items())}")
    print(f"Stock Snapshots: {len(data_store.get_stock_snapshots())}")
    print(f"Signals: {len(data_store.get_signals())}")

if __name__ == "__main__":
    run_pipeline()
