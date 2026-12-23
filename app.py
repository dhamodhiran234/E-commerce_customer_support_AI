import os, json, uuid, datetime, logging
import mysql.connector
import groq
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv(override=True)
app = FastAPI(title="SoundNest support")
app.mount("/static", StaticFiles(directory="static"), name="static")
API_KEY = os.getenv("GROQ_API_KEY", "").strip()
if not API_KEY.startswith("gsk_"):
    raise SystemExit("Add GROQ_API_KEY to your .env file")
client = groq.Groq(api_key=API_KEY)
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
SESSIONS = {}                           # in memory: cleared on restart

def query(sql, params=(), write=False):
    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"), user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"), database="shopdb")
    try:
        cur = db.cursor(dictionary=True)
        cur.execute(sql, params)
        if write:
            db.commit()
            return cur.lastrowid
        return cur.fetchall()
    finally:
        db.close()

def search_products(keywords="", max_price=None, in_stock_only=False):
    keywords = keywords or ""
    sql, p = "SELECT * FROM products WHERE 1=1", []
    for word in keywords.split():
        sql += " AND CONCAT_WS(' ',name,category,description) LIKE %s"
        p.append(f"%{word}%")
    if max_price is not None:
        sql += " AND price <= %s"
        p.append(max_price)
    if in_stock_only:
        sql += " AND stock > 0"
    return query(sql + " ORDER BY price", p)

def get_order(order_id):
    oid = order_id.strip().upper()
    order = query("SELECT * FROM orders WHERE order_id=%s", (oid,))
    if not order:
        return {"error": f"No order found with ID {oid}"}
    order[0]["items"] = query(
        "SELECT p.name,p.category,p.price,i.qty FROM order_items i "
        "JOIN products p ON p.id=i.product_id WHERE i.order_id=%s", (oid,))
    return order[0]

def get_policies(type):
    return query("SELECT title,content FROM info WHERE type=%s", (type,))

def create_ticket(issue, order_id=None):
    tid = query("INSERT INTO tickets(order_id,issue) VALUES(%s,%s)", (order_id, issue), write=True)
    return {"ticket_id": tid}

def tool(name, description, props, required=()):
    return {"type": "function", "function": {
        "name": name, "description": description, "parameters":
        {"type": "object", "properties": props, "required": list(required)}}}

S = {"type": "string"}
TOOLS = [
    tool("search_products", "Search the catalogue. All keywords must match, so use few. "
         "Call with no arguments to list everything.",
         {"keywords": S, "max_price": {"type": "number"}, "in_stock_only": {"type": "boolean"}}),
    tool("get_order", "Get status, dates and items of one order.", {"order_id": S}, ["order_id"]),
    tool("get_policies", "Get official policy or FAQ text.",
         {"type": {"type": "string", "enum": ["shipping", "returns", "faq"]}}, ["type"]),
    tool("create_ticket", "Hand an unresolved issue to human support. Only after the customer agrees.",
         {"issue": S, "order_id": S}, ["issue"]),
]
FUNCS = {f.__name__: f for f in (search_products, get_order, get_policies, create_ticket)}

SYSTEM = """You are the support assistant for SoundNest, a fictional online store. Prices are in INR.
Today is {today}.
- State product, order and policy facts only from tool results. If the data does not say, say so.
- If information such as an order ID or which product is missing, ask one short question.
- Use earlier messages to resolve "it", "these" or "cheaper".
- For recommendations and comparisons, explain using price, stock and listed features.
- For return questions, count days from delivery, not from the order date.
- If you cannot resolve something, offer a support ticket. Never claim a refund or cancellation was done.
- Keep replies short, in plain text."""

def ask(history):
    system = {"role": "system", "content": SYSTEM.format(today=datetime.date.today())}
    for _ in range(6):
        r = client.chat.completions.create(
            model=MODEL, messages=[system] + history, tools=TOOLS,
            max_completion_tokens=4000)
        msg = r.choices[0].message
        if not msg.tool_calls:
            history.append({"role": "assistant", "content": msg.content or ""})
            return msg.content or "Sorry, I could not answer that. Please rephrase."
        history.append({"role": "assistant", "content": msg.content or "",
                        "tool_calls": [c.model_dump() for c in msg.tool_calls]})
        for call in msg.tool_calls:
            try:
                args = json.loads(call.function.arguments or "{}")
                out = FUNCS[call.function.name](**args)
            except Exception:
                logging.exception("Tool failed")
                out = {"error": "The data is unavailable right now."}
            history.append({"role": "tool", "tool_call_id": call.id,
                            "content": json.dumps(out, default=str)})
    raise RuntimeError("Too many tool calls")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    session_id: str | None = None

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/chat")
def chat(data: ChatRequest):
    message = data.message.strip()
    if not message:
        raise HTTPException(400, "Please type a message.")
    sid = data.session_id if data.session_id in SESSIONS else str(uuid.uuid4())
    history = list(SESSIONS.get(sid, []))  # copy, so a failed turn is not saved
    history.append({"role": "user", "content": message})
    try:
        reply = ask(history)
    except groq.AuthenticationError:
        logging.error("Groq rejected the API key. Create a new key and update .env")
        raise HTTPException(502, "The API key was rejected. Check GROQ_API_KEY in .env.")
    except Exception:
        logging.exception("Chat failed")
        raise HTTPException(502, "The assistant is unavailable. Please try again.")
    SESSIONS[sid] = history
    return {"reply": reply, "session_id": sid}
