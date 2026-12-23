SoundNest: AI E-commerce Customer Support Assistant

A chat assistant for a fictional online store. It answers questions about products, orders, shipping, returns and refunds using data stored in MySQL. All customer data is fictional.

Features
Product search, recommendations, comparisons, price and stock checks
Order status and delivery date by order ID, including unknown IDs
Shipping, return, refund and FAQ answers from stored policies
Follow-up questions within a conversation
Support tickets for unresolved issues
Tech stack

HTML, CSS, JavaScript, FastAPI, MySQL 8, and Groq (openai/gpt-oss-120b).

Architecture
POST /chat
messages and tool calls
parameterised SQL
Browser chat
FastAPI
Groq LLM
MySQL
The browser sends the question and session ID to FastAPI.
FastAPI sends the conversation and tool definitions to the model.
The model requests a tool: search_products, get_order, get_policies or create_ticket.
FastAPI runs it against MySQL and returns the result to the model.
The model writes a reply based on that result.

The model never connects to the database directly. History is held in server memory for each session.

Path	Purpose
app.py	API, tools and model calls
schema.sql	Tables and sample data
static/	Chat interface
.env.example	Settings template
Setup

Requirements: Python 3.10+, MySQL 8 and a Groq API key.

Clone the project:
bash
git clone https://github.com/dhamodhiran234/E-commerce_customer_support_AI.git
cd E-commerce_customer_support_AI
In MySQL Workbench, as root, open and run schema.sql. This drops and recreates shopdb.
Create a limited database user:
sql
CREATE USER 'shop_app'@'localhost' IDENTIFIED BY 'choose_a_password';
GRANT SELECT ON shopdb.* TO 'shop_app'@'localhost';
GRANT INSERT ON shopdb.tickets TO 'shop_app'@'localhost';
Install packages (Windows):
bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

On Mac/Linux, use python3 and source venv/bin/activate.

Copy .env.example to .env, then add your Groq key and database password. Never commit .env.
Run
bash
uvicorn app:app --reload

Open http://127.0.0.1:8000

Sample queries
Show me wireless headphones under ₹2,000.
Which would you recommend and why?
My order ID is ORD1005. When will it arrive?
Can I return this product after 10 days?
I received a damaged product. What should I do?
Limitations
There is no login, so anyone with an order ID can view that order.
Chat history clears when the server restarts.
AI replies can be wrong, despite being grounded in tool results.
Sample order dates are around December 2026.
