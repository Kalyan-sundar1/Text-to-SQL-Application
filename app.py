import streamlit as st
from llm import generate_sql
from db import run_query, get_schema
from utils import detect_chart_type, plot_chart
from db import get_db_structure

st.set_page_config(page_title="Text-to-SQL App", layout="wide")

st.sidebar.title("📂 Database Schema")

db_structure = get_db_structure()

for table, columns in db_structure.items():
    with st.sidebar.expander(f"📁 {table}"):
        for col in columns:
            st.sidebar.write(f"- {col}")

st.title("🧠 Text-to-SQL Data Assistant")

query = st.text_input("Ask your question:")

if st.button("Submit Query"):

    schema = get_schema()

    sql_query = generate_sql(query, schema)

    st.subheader("Generated SQL")
    st.code(sql_query)

    result = run_query(sql_query)

    if isinstance(result, str):
        st.error(result)
    else:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📊 Data")
            st.dataframe(result)

        chart_type = detect_chart_type(query)
        fig = plot_chart(result, chart_type)

        if fig:
            with col2:
                st.subheader(f"📈 {chart_type.capitalize()} Chart")
                st.plotly_chart(fig)