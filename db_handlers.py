import pandas as pd
from sqlalchemy import create_engine
from pymongo import MongoClient
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

class BaseIngestor:
    def ingest(self, df: pd.DataFrame, table_name: str):
        raise NotImplementedError("Subclasses must implement ingest method")

    def test_connection(self) -> bool:
        raise NotImplementedError("Subclasses must implement test_connection method")

class SQLIngestor(BaseIngestor):
    def __init__(self, connection_string: str = "sqlite:///data.db"):
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)

    def test_connection(self) -> bool:
        try:
            with self.engine.connect() as conn:
                return True
        except Exception as e:
            print(f"SQL Connection failed: {e}")
            return False

    def ingest(self, df: pd.DataFrame, table_name: str):
        df.to_sql(table_name, self.engine, if_exists='replace', index=False)
        print(f"Data successfully ingested into SQL table: {table_name}")

class MongoIngestor(BaseIngestor):
    def __init__(self, connection_string: str = "mongodb://localhost:27017/", database_name: str = "csv_db"):
        self.client = MongoClient(connection_string, serverSelectionTimeoutMS=2000)
        self.db = self.client[database_name]

    def test_connection(self) -> bool:
        try:
            self.client.admin.command('ping')
            return True
        except Exception as e:
            print(f"MongoDB Connection failed: {e}")
            return False

    def ingest(self, df: pd.DataFrame, table_name: str):
        collection = self.db[table_name]
        data_dict = df.to_dict("records")
        collection.insert_many(data_dict)
        print(f"Data successfully ingested into MongoDB collection: {table_name}")

class Neo4jIngestor(BaseIngestor):
    def __init__(self, uri: str = "bolt://localhost:7687", user: str = "neo4j", password: str = "password"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def test_connection(self) -> bool:
        try:
            self.driver.verify_connectivity()
            return True
        except Exception as e:
            print(f"Neo4j Connection failed: {e}")
            return False

    def close(self):
        self.driver.close()

    def ingest(self, df: pd.DataFrame, table_name: str):
        with self.driver.session() as session:
            for index, row in df.iterrows():
                # Generic ingestion: Create nodes with label as table_name and properties from row
                props = row.to_dict()
                query = f"CREATE (n:{table_name}) SET n = $props"
                session.run(query, props=props)
        print(f"Data successfully ingested into Neo4j nodes with label: {table_name}")
