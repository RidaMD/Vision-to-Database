import pandas as pd
import sys
import argparse
from db_handlers import SQLIngestor, MongoIngestor, Neo4jIngestor

def main():
    parser = argparse.ArgumentParser(description="Ingest CSV data into various databases.")
    parser.add_argument("csv_path", help="Path to the CSV file")
    parser.add_argument("db_type", choices=["sql", "mongo", "neo4j"], help="Type of database to ingest into")
    parser.add_argument("--table", default="csv_data", help="Table or collection name")
    parser.add_argument("--conn", help="Connection string (optional)")

    args = parser.parse_args()

    try:
        if args.csv_path.endswith('.csv'):
            df = pd.read_csv(args.csv_path)
        elif args.csv_path.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(args.csv_path)
        else:
            print("Unsupported file format. Please provide a .csv or .xlsx file.")
            sys.exit(1)
        print(f"Read {len(df)} rows from {args.csv_path}")
    except Exception as e:
        print(f"Error reading CSV: {e}")
        sys.exit(1)

    if args.db_type == "sql":
        ingestor = SQLIngestor(args.conn) if args.conn else SQLIngestor()
    elif args.db_type == "mongo":
        ingestor = MongoIngestor(args.conn) if args.conn else MongoIngestor()
    elif args.db_type == "neo4j":
        # Note: Neo4j requires user/pass which could be in conn string or env
        ingestor = Neo4jIngestor() # Defaults to bolt://localhost:7687
    
    ingestor.ingest(df, args.table)

if __name__ == "__main__":
    main()
