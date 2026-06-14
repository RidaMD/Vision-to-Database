import streamlit as st
import pandas as pd
import os
from db_handlers import SQLIngestor, MongoIngestor, Neo4jIngestor

st.set_page_config(page_title="Data Ingestor Pro", page_icon="🚀", layout="wide")

# Custom CSS for a premium look
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #007bff;
        color: white;
    }
    .stDownloadButton>button {
        width: 100%;
    }
    .success-text {
        color: #28a745;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 Data Ingestor Pro")
st.markdown("Easily ingest your **CSV** or **Excel** files into **SQL**, **NoSQL**, or **Graph** databases.")

# Session state for connection status
if 'conn_verified' not in st.session_state:
    st.session_state.conn_verified = False
if 'active_ingestor' not in st.session_state:
    st.session_state.active_ingestor = None

with st.sidebar:
    st.header("1. Database Connection")
    db_type = st.selectbox("Select Database Type", ["SQL (SQLite/Postgres)", "MongoDB", "Neo4j"], disabled=st.session_state.conn_verified)
    
    conn_str = ""
    if db_type == "SQL (SQLite/Postgres)":
        conn_str = st.text_input("Connection String", value="sqlite:///data.db", help="e.g., sqlite:///data.db or postgresql://user:pass@host/db", disabled=st.session_state.conn_verified)
    elif db_type == "MongoDB":
        conn_str = st.text_input("Connection String", value="mongodb://localhost:27017/", help="e.g., mongodb://localhost:27017/", disabled=st.session_state.conn_verified)
    elif db_type == "Neo4j":
        conn_str = st.text_input("URI", value="bolt://localhost:7687", disabled=st.session_state.conn_verified)
        neo_user = st.text_input("User", value="neo4j", disabled=st.session_state.conn_verified)
        neo_pass = st.text_input("Password", type="password", disabled=st.session_state.conn_verified)

    if not st.session_state.conn_verified:
        if st.button("Verify Connection"):
            with st.spinner("Verifying..."):
                try:
                    if db_type == "SQL (SQLite/Postgres)":
                        ingestor = SQLIngestor(conn_str)
                    elif db_type == "MongoDB":
                        ingestor = MongoIngestor(conn_str)
                    elif db_type == "Neo4j":
                        ingestor = Neo4jIngestor(conn_str, neo_user, neo_pass)
                    
                    if ingestor.test_connection():
                        st.session_state.conn_verified = True
                        st.session_state.active_ingestor = ingestor
                        st.success("Connection Verified!")
                        st.rerun()
                    else:
                        st.error("Connection Failed. Check credentials.")
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        st.markdown("<p class='success-text'>✅ Connection Active</p>", unsafe_allow_html=True)
        if st.button("Reset Connection"):
            st.session_state.conn_verified = False
            st.session_state.active_ingestor = None
            st.rerun()

# main area
if st.session_state.conn_verified:
    st.header("2. Data Ingestion")
    table_name = st.text_input("Table/Collection Name", value="my_data")
    uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx", "xls"])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            st.subheader("Data Preview")
            st.dataframe(df.head(10), use_container_width=True)
            st.info(f"Total Rows: {len(df)}")

            if st.button("Start Ingestion"):
                with st.spinner("Ingesting data..."):
                    try:
                        st.session_state.active_ingestor.ingest(df, table_name)
                        st.success(f"Successfully ingested {len(df)} rows!")
                        st.balloons()
                    except Exception as e:
                        st.error(f"Ingestion failed: {e}")
        except Exception as e:
            st.error(f"Error reading file: {e}")
else:
    st.info("👈 Please verify your database connection in the sidebar to enable ingestion.")

st.divider()
st.caption("Built with ❤️ using Streamlit and Pandas")
