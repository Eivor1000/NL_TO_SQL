"""
SQL Query Generator Module
Uses LangChain to convert natural language queries to SQL
Includes few-shot prompting, validation, and safety checks
"""

import os
import sqlite3
from typing import Dict, List, Tuple, Optional
from dotenv import load_dotenv
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_community.utilities import SQLDatabase
from langchain.chains import create_sql_query_chain
import re

# Load environment variables
load_dotenv()


class SQLQueryGenerator:
    """
    Natural Language to SQL Query Generator using LangChain

    Features:
    - Few-shot prompting for better accuracy
    - Query validation
    - Safety checks for destructive operations
    - Schema-aware query generation
    """

    def __init__(self, db_path: str = "ecommerce.db", model_name: str = None, temperature: float = 0.0):
        """
        Initialize the SQL Query Generator with Groq

        Args:
            db_path: Path to SQLite database
            model_name: Groq model name (defaults to llama-3.3-70b-versatile)
            temperature: Model temperature (0.0 for deterministic)
        """
        self.db_path = db_path
        self.temperature = temperature if temperature is not None else float(os.getenv("TEMPERATURE", "0.0"))
        self.model_name = model_name or os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")

        # Initialize Groq LLM
        try:
            from langchain_groq import ChatGroq
        except ImportError:
            raise ImportError(
                "langchain-groq not installed. Run: pip install langchain-groq"
            )

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found in environment variables.\n"
                "Get your FREE API key at: https://console.groq.com/keys"
            )

        self.llm = ChatGroq(
            model=self.model_name,
            temperature=self.temperature,
            groq_api_key=api_key
        )

        # Initialize database connection
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")

        # Create custom prompt with few-shot examples
        self.prompt = self._create_few_shot_prompt()

        # Create the SQL chain
        self.sql_chain = create_sql_query_chain(self.llm, self.db)

    def _create_few_shot_prompt(self) -> PromptTemplate:
        """
        Create a prompt template with few-shot examples

        Returns:
            PromptTemplate with examples
        """

        few_shot_examples = """
You are a SQL expert. Given an input question, create a syntactically correct SQLite query.

Here are some examples of natural language questions and their corresponding SQL queries:

Example 1:
Question: "Show me all customers from the USA"
SQL: SELECT * FROM customers WHERE country = 'USA';

Example 2:
Question: "What are the top 5 most expensive products?"
SQL: SELECT name, price FROM products ORDER BY price DESC LIMIT 5;

Example 3:
Question: "How many orders were placed in 2024?"
SQL: SELECT COUNT(*) as order_count FROM orders WHERE strftime('%Y', order_date) = '2024';

Example 4:
Question: "Show me the total revenue by category"
SQL: SELECT c.name as category, SUM(oi.quantity * oi.price) as total_revenue
FROM categories c
JOIN products p ON c.id = p.category_id
JOIN order_items oi ON p.id = oi.product_id
GROUP BY c.name
ORDER BY total_revenue DESC;

Example 5:
Question: "Which customers have spent more than $1000?"
SQL: SELECT c.name, c.email, SUM(o.total_amount) as total_spent
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name, c.email
HAVING SUM(o.total_amount) > 1000
ORDER BY total_spent DESC;

Example 6:
Question: "What's the average rating for each product category?"
SQL: SELECT c.name as category, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count
FROM categories c
JOIN products p ON c.id = p.category_id
JOIN reviews r ON p.id = r.product_id
GROUP BY c.id, c.name
ORDER BY avg_rating DESC;

Example 7:
Question: "Show me products that are low in stock (less than 20 items)"
SQL: SELECT name, brand, stock_quantity FROM products WHERE stock_quantity < 20 ORDER BY stock_quantity ASC;

IMPORTANT RULES:
1. Only generate SELECT queries unless explicitly asked for UPDATE/DELETE
2. Use proper JOINs when querying multiple tables
3. Use SQLite date functions (strftime) for date operations
4. Always use meaningful column aliases
5. Include appropriate WHERE, GROUP BY, HAVING, and ORDER BY clauses as needed
6. For SQLite, use LIMIT for top N queries
7. Use aggregate functions (COUNT, SUM, AVG, MAX, MIN) appropriately

Database Schema:
{schema}

Question: {question}

SQL Query:"""

        return PromptTemplate(
            input_variables=["schema", "question"],
            template=few_shot_examples
        )

    def get_schema_info(self) -> str:
        """
        Get database schema information

        Returns:
            Formatted string with schema details
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()

        schema_info = []
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()

            col_info = ", ".join([f"{col[1]} ({col[2]})" for col in columns])
            schema_info.append(f"{table_name}: {col_info}")

        conn.close()
        return "\n".join(schema_info)

    def validate_query(self, query: str) -> Tuple[bool, Optional[str]]:
        """
        Validate SQL query for syntax and safety

        Args:
            query: SQL query string

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not query or not query.strip():
            return False, "Empty query"

        query_upper = query.upper().strip()

        # Check for destructive operations
        destructive_keywords = ['DROP', 'DELETE', 'TRUNCATE', 'ALTER']
        for keyword in destructive_keywords:
            if keyword in query_upper:
                return False, f"Destructive operation detected: {keyword}. This query requires manual review."

        # Warn for UPDATE operations
        if 'UPDATE' in query_upper:
            return False, "UPDATE operation detected. Please confirm this is intentional."

        # Basic syntax validation
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # Use EXPLAIN to validate without executing
            cursor.execute(f"EXPLAIN QUERY PLAN {query}")
            conn.close()
            return True, None
        except sqlite3.Error as e:
            return False, f"SQL syntax error: {str(e)}"

    def clean_sql_query(self, query: str) -> str:
        """
        Clean and format SQL query from LLM output

        Args:
            query: Raw query from LLM

        Returns:
            Cleaned SQL query
        """
        # Remove markdown code blocks if present
        query = re.sub(r'```sql\s*', '', query)
        query = re.sub(r'```\s*', '', query)

        # Remove extra whitespace
        query = ' '.join(query.split())

        # Remove any explanatory text before SELECT
        if 'SELECT' in query.upper():
            select_idx = query.upper().index('SELECT')
            query = query[select_idx:]

        # Ensure query ends with semicolon
        query = query.strip()
        if not query.endswith(';'):
            query += ';'

        return query

    def generate_sql(self, natural_language_query: str) -> Dict[str, any]:
        """
        Generate SQL from natural language query

        Args:
            natural_language_query: User's question in natural language

        Returns:
            Dictionary with query, validation status, and any errors
        """
        try:
            # Get schema information
            schema = self.get_schema_info()

            # Generate SQL using the chain
            sql_query = self.sql_chain.invoke({"question": natural_language_query})

            # Clean the generated query
            sql_query = self.clean_sql_query(sql_query)

            # Validate the query
            is_valid, error_msg = self.validate_query(sql_query)

            return {
                "success": True,
                "sql_query": sql_query,
                "is_valid": is_valid,
                "validation_error": error_msg,
                "natural_query": natural_language_query
            }

        except Exception as e:
            return {
                "success": False,
                "sql_query": None,
                "is_valid": False,
                "validation_error": f"Error generating SQL: {str(e)}",
                "natural_query": natural_language_query
            }

    def execute_query(self, sql_query: str) -> Dict[str, any]:
        """
        Execute SQL query and return results

        Args:
            sql_query: SQL query to execute

        Returns:
            Dictionary with results or error
        """
        try:
            # Validate before executing
            is_valid, error_msg = self.validate_query(sql_query)
            if not is_valid:
                return {
                    "success": False,
                    "error": error_msg,
                    "results": None,
                    "columns": None
                }

            # Execute query
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(sql_query)

            # Fetch results
            results = cursor.fetchall()
            columns = [description[0] for description in cursor.description] if cursor.description else []

            conn.close()

            return {
                "success": True,
                "results": results,
                "columns": columns,
                "row_count": len(results)
            }

        except sqlite3.Error as e:
            return {
                "success": False,
                "error": f"Execution error: {str(e)}",
                "results": None,
                "columns": None
            }

    def process_query(self, natural_language_query: str) -> Dict[str, any]:
        """
        Complete pipeline: generate SQL and execute

        Args:
            natural_language_query: User's question in natural language

        Returns:
            Dictionary with SQL, results, and metadata
        """
        # Generate SQL
        generation_result = self.generate_sql(natural_language_query)

        if not generation_result["success"] or not generation_result["is_valid"]:
            return {
                "success": False,
                "natural_query": natural_language_query,
                "sql_query": generation_result.get("sql_query"),
                "error": generation_result.get("validation_error"),
                "results": None,
                "columns": None
            }

        # Execute query
        sql_query = generation_result["sql_query"]
        execution_result = self.execute_query(sql_query)

        return {
            "success": execution_result["success"],
            "natural_query": natural_language_query,
            "sql_query": sql_query,
            "results": execution_result.get("results"),
            "columns": execution_result.get("columns"),
            "row_count": execution_result.get("row_count"),
            "error": execution_result.get("error")
        }


def get_table_schemas() -> Dict[str, List[str]]:
    """
    Get detailed schema information for all tables

    Returns:
        Dictionary mapping table names to their column definitions
    """
    db_path = os.getenv("DATABASE_PATH", "ecommerce.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    schemas = {}

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()

    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()

        col_defs = []
        for col in columns:
            col_def = f"{col[1]} {col[2]}"
            if col[3]:  # NOT NULL
                col_def += " NOT NULL"
            if col[5]:  # PRIMARY KEY
                col_def += " PRIMARY KEY"
            col_defs.append(col_def)

        schemas[table_name] = col_defs

    conn.close()
    return schemas


if __name__ == "__main__":
    # Test the generator
    print("Testing SQL Query Generator...")

    generator = SQLQueryGenerator()

    test_queries = [
        "Show me all customers from the USA",
        "What are the top 5 most expensive products?",
        "How many orders were delivered?",
    ]

    for query in test_queries:
        print(f"\nQuery: {query}")
        result = generator.process_query(query)

        if result["success"]:
            print(f"SQL: {result['sql_query']}")
            print(f"Results: {result['row_count']} rows")
        else:
            print(f"Error: {result['error']}")
