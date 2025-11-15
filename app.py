"""
Natural Language to SQL Query Generator - Streamlit Application
Interactive UI for converting natural language to SQL queries using LangChain
"""

import streamlit as st
import pandas as pd
import os
from sql_generator import SQLQueryGenerator, get_table_schemas
from pygments import highlight
from pygments.lexers.sql import SqlLexer
from pygments.formatters.html import HtmlFormatter
import sqlite3


# Page configuration
st.set_page_config(
    page_title="NL to SQL Generator",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sql-box {
        background-color: #f8f9fa;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .example-query {
        background-color: #e9ecef;
        padding: 0.5rem 1rem;
        border-radius: 0.3rem;
        margin: 0.3rem 0;
        cursor: pointer;
        transition: background-color 0.2s;
    }
    .example-query:hover {
        background-color: #dee2e6;
    }
    .schema-table {
        font-size: 0.9rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def highlight_sql(sql_code):
    """Apply syntax highlighting to SQL code"""
    try:
        formatter = HtmlFormatter(style='colorful', noclasses=True)
        highlighted = highlight(sql_code, SqlLexer(), formatter)
        return highlighted
    except:
        return f"<pre>{sql_code}</pre>"


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    if 'generator' not in st.session_state:
        try:
            st.session_state.generator = SQLQueryGenerator()
        except Exception as e:
            st.session_state.generator = None
            st.session_state.init_error = str(e)


def display_database_stats():
    """Display database statistics in sidebar"""
    try:
        db_path = os.getenv("DATABASE_PATH", "ecommerce.db")
        if not os.path.exists(db_path):
            st.sidebar.warning("⚠️ Database not found. Please run setup_database.py first.")
            return

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        st.sidebar.subheader("📊 Database Statistics")

        tables = {
            "Customers": "customers",
            "Products": "products",
            "Categories": "categories",
            "Orders": "orders",
            "Order Items": "order_items",
            "Reviews": "reviews"
        }

        for display_name, table_name in tables.items():
            try:
                count = cursor.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
                st.sidebar.metric(display_name, f"{count:,}")
            except:
                pass

        conn.close()
    except Exception as e:
        st.sidebar.error(f"Error loading database stats: {str(e)}")


def display_schema():
    """Display database schema in an expandable section"""
    with st.expander("📋 Database Schema Reference", expanded=False):
        schemas = get_table_schemas()

        col1, col2 = st.columns(2)

        tables_list = list(schemas.items())
        mid = len(tables_list) // 2

        with col1:
            for table_name, columns in tables_list[:mid]:
                st.markdown(f"**`{table_name}`**")
                for col in columns:
                    st.markdown(f"  - `{col}`")
                st.markdown("---")

        with col2:
            for table_name, columns in tables_list[mid:]:
                st.markdown(f"**`{table_name}`**")
                for col in columns:
                    st.markdown(f"  - `{col}`")
                st.markdown("---")


def display_example_queries():
    """Display clickable example queries"""
    st.subheader("💡 Example Queries")

    examples = {
        "Simple Queries": [
            "Show me all customers from the USA",
            "List all products under $50",
            "How many orders are currently pending?",
            "Show me all 5-star reviews"
        ],
        "Aggregations": [
            "What's the total revenue by category?",
            "Show me the average product price per brand",
            "How many customers joined in 2024?",
            "What's the average order value by country?"
        ],
        "Joins & Complex": [
            "Which customers have spent more than $1000?",
            "Show me the top 10 most reviewed products",
            "What are the best-selling products in Electronics?",
            "List customers who haven't placed any orders yet"
        ],
        "Advanced": [
            "Show monthly revenue trends for 2024",
            "Which products have the highest average ratings?",
            "Find customers with more than 3 delivered orders",
            "What's the most popular product category by sales volume?"
        ]
    }

    cols = st.columns(2)

    for idx, (category, queries) in enumerate(examples.items()):
        with cols[idx % 2]:
            st.markdown(f"**{category}**")
            for query in queries:
                if st.button(query, key=f"example_{query}", use_container_width=True):
                    st.session_state.selected_query = query
                    st.rerun()


def main():
    """Main application function"""

    # Initialize session state
    initialize_session_state()

    # Header
    st.markdown('<div class="main-header">🔍 Natural Language to SQL Generator</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Convert your questions into SQL queries using AI</div>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.title("⚙️ Configuration")

        # Check if generator is initialized
        if st.session_state.generator is None:
            st.error("❌ Failed to initialize SQL Generator")
            if hasattr(st.session_state, 'init_error'):
                st.error(f"Error: {st.session_state.init_error}")
                st.info("💡 Make sure GROQ_API_KEY is set in your .env file")
                st.info("🔗 Get your FREE key at: https://console.groq.com/keys")
            return

        # Model information
        st.info(f"⚡ Groq LLM")
        st.info(f"📝 Model: {st.session_state.generator.model_name}")
        st.info(f"🌡️ Temperature: {st.session_state.generator.temperature}")

        st.markdown("---")

        # Database stats
        display_database_stats()

        st.markdown("---")

        # Query history
        if st.session_state.query_history:
            st.subheader("📜 Recent Queries")
            for idx, query in enumerate(reversed(st.session_state.query_history[-5:])):
                with st.expander(f"{idx+1}. {query[:30]}...", expanded=False):
                    st.code(query, language=None)

    # Main content area
    display_schema()

    st.markdown("---")

    # Query input
    st.subheader("💬 Enter Your Question")

    # Check if example was clicked
    default_query = st.session_state.get('selected_query', '')
    if default_query:
        del st.session_state.selected_query

    user_query = st.text_area(
        "Ask a question about your e-commerce data:",
        value=default_query,
        height=100,
        placeholder="e.g., Show me the top 10 customers by total spending",
        help="Enter your question in plain English. The AI will convert it to SQL."
    )

    col1, col2, col3 = st.columns([1, 1, 4])

    with col1:
        generate_button = st.button("🚀 Generate SQL", type="primary", use_container_width=True)

    with col2:
        if st.button("🗑️ Clear", use_container_width=True):
            st.rerun()

    # Process query
    if generate_button and user_query.strip():
        with st.spinner("🔄 Generating SQL query..."):
            result = st.session_state.generator.process_query(user_query)

            # Add to history
            if user_query not in st.session_state.query_history:
                st.session_state.query_history.append(user_query)

            st.markdown("---")

            # Display results
            if result["success"]:
                # Success message
                st.markdown(
                    f'<div class="success-box">✅ Query generated and executed successfully!</div>',
                    unsafe_allow_html=True
                )

                # Display SQL query
                st.subheader("📝 Generated SQL Query")
                sql_highlighted = highlight_sql(result["sql_query"])
                st.markdown(sql_highlighted, unsafe_allow_html=True)

                # Copy button for SQL
                st.code(result["sql_query"], language="sql")

                # Display results
                st.subheader("📊 Query Results")

                if result["results"]:
                    # Convert to DataFrame
                    df = pd.DataFrame(result["results"], columns=result["columns"])

                    # Display metrics
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Rows Returned", f"{result['row_count']:,}")
                    with col2:
                        st.metric("Columns", len(result["columns"]))

                    # Display table
                    st.dataframe(df, use_container_width=True, height=400)

                    # Download button
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download as CSV",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("ℹ️ Query executed successfully but returned no results.")

            else:
                # Error message
                st.markdown(
                    f'<div class="error-box">❌ Error: {result["error"]}</div>',
                    unsafe_allow_html=True
                )

                if result.get("sql_query"):
                    st.subheader("📝 Generated SQL Query (with errors)")
                    st.code(result["sql_query"], language="sql")

                # Suggestions
                st.markdown("### 💡 Suggestions:")
                st.markdown("""
                - Try rephrasing your question
                - Make sure you're asking about data that exists in the database
                - Check the schema reference above for available tables and columns
                - Start with a simpler query and gradually add complexity
                """)

    elif generate_button:
        st.warning("⚠️ Please enter a question first.")

    # Display example queries
    st.markdown("---")
    display_example_queries()

    # Footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; color: #666; padding: 2rem;'>
            <p>Built with LangChain, Groq, and Streamlit</p>
            <p>💡 Tip: Start with simple queries and explore the example queries above</p>
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    # Check if database exists
    db_path = os.getenv("DATABASE_PATH", "ecommerce.db")
    if not os.path.exists(db_path):
        st.error("❌ Database not found!")
        st.info("Please run `python setup_database.py` first to create the database.")
        st.stop()

    main()
