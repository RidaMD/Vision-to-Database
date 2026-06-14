# 🚀 Data Ingestor Pro

A versatile utility to ingest **CSV** and **Excel** files into **SQL** (SQLite, PostgreSQL), **NoSQL** (MongoDB), and **Graph** (Neo4j) databases. Now featuring a premium **Streamlit** dashboard!

## ✨ Features
- 📊 **Multi-format Support**: Ingest both `.csv` and `.xlsx`/`.xls` files.
- 🗄️ **Multi-database Support**: 
  - **SQL**: SQLite, PostgreSQL, MySQL (via SQLAlchemy).
  - **NoSQL**: MongoDB.
  - **Graph**: Neo4j.
- 🎨 **Streamlit GUI**: User-friendly web interface with mandatory connection validation before ingestion.
- 💻 **CLI Interface**: Robust command-line tool for automated workflows.

## 🛠️ Installation

1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Usage

### 🌐 Streamlit GUI (Recommended)
Launch the interactive dashboard:
```bash
streamlit run app.py
```

### 💻 CLI Usage
#### SQL Ingestion (SQLite)
```bash
python ingest.py sample.csv sql --table test_table --conn sqlite:///test.db
```

#### Excel Ingestion
```bash
python ingest.py data.xlsx sql --table excel_data
```

## ✅ Verification

After ingestion, you can verify your data using the following methods:

### 1. SQL (SQLite/PostgreSQL)
Query the database using the CLI or a Python snippet:
```bash
# SQLite CLI
sqlite3 test.db "SELECT * FROM test_table LIMIT 5;"
```
Or use the **Streamlit Preview** directly in the app.

### 2. MongoDB
Use the MongoDB shell (`mongosh`) or Python:
```javascript
// In mongosh
use csv_db
db.my_data.find().limit(5)
```

### 3. Neo4j
Open the **Neo4j Browser** (usually at `http://localhost:7474`) and run:
```cypher
MATCH (n:my_data) RETURN n LIMIT 5
```

## 📂 Project Structure
- `app.py`: The Streamlit web application.
- `ingest.py`: Core CLI logic and file reader.
- `db_handlers.py`: Modular database implementation layers.
- `requirements.txt`: Python package dependencies.
- `vision/`: Virtual environment.

## 📝 License
MIT
