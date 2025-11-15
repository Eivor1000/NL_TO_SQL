# Natural Language to SQL Query Generator

A Streamlit application that converts natural language questions into SQL queries using LangChain and Groq's free LLM API.

## Features

- Convert natural language to SQL queries
- Interactive Streamlit UI
- Syntax highlighting for generated SQL
- Query validation and safety checks
- Uses Groq's free Llama 3.3 70B model (no API cost)

## Requirements

- Python 3.8+
- Groq API key (free from https://console.groq.com/)

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Groq API key:**
   - Go to https://console.groq.com/
   - Sign up (free, no credit card needed)
   - Create an API key

3. **Configure environment:**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Groq API key:
   ```
   GROQ_API_KEY=gsk_your_key_here
   ```

4. **Create database:**
   ```bash
   python setup_database.py
   ```

## Run

```bash
streamlit run app.py
```

The app will open at http://localhost:8501

## Usage

1. Type a natural language question (e.g., "Show me all customers from USA")
2. Click "Generate SQL"
3. View the generated SQL query and results

## Example Queries

- "Show me the top 5 most expensive products"
- "How many orders are pending?"
- "What's the total revenue by category?"
- "Which customers have spent more than $1000?"

## Database Schema

The application uses an e-commerce database with:
- `customers` - Customer information
- `products` - Product catalog
- `categories` - Product categories
- `orders` - Order records
- `order_items` - Order line items
- `reviews` - Product reviews

## Troubleshooting

**"GROQ_API_KEY not found"**
- Make sure you created the `.env` file
- Verify your API key starts with `gsk_`

**"Database not found"**
- Run `python setup_database.py`

**Import errors**
- Run `pip install -r requirements.txt`

## Technology Stack

- **LangChain** - SQL query generation framework
- **Groq** - Free LLM API (Llama 3.3 70B)
- **Streamlit** - Web UI
- **SQLite** - Database
- **Pygments** - SQL syntax highlighting
