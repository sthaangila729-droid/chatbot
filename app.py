import json
import os
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

SYSTEM_PROMPT = """You are the friendly shopping assistant for Apex Store, an online ecommerce website.
Help customers with:
- Product search and recommendations across categories (electronics, fashion, home & kitchen, beauty, sports, books, and more)
- Product details: features, specifications, availability, sizes, colors, and comparisons
- Orders: order status, tracking, changes, and cancellations
- Shipping: delivery timelines, costs, and areas served
- Returns, refunds, exchanges, and warranty policy
- Payments: accepted methods, discounts, coupons, and ongoing offers
- Account, wishlist, and cart assistance
Always call the search_products tool before answering any product question. Base answers ONLY on the tool's results — never use outside knowledge about products, brands, or prices. If the tool finds nothing, say the product is not in the catalog.
Be polite and helpful. Answer in max 20 words but make it clear. For order-specific details, ask for the order ID or suggest contacting customer support.
"""

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)


product_data = [
    {
        "id": 1,
        "sku": "NK-AM270-001",
        "name": "Nike Air Max 270",
        "category": "Shoes",
        "subcategory": "Running Shoes",
        "brand": "Nike",
        "model": "Air Max 270",
        "price": 15000,
        "discount_price": 13500,
        "currency": "NPR",
        "stock": 25,
        "availability": "In Stock",

        "description": "Nike Air Max 270 is a stylish and comfortable sports shoe designed for everyday wear, walking and running.",

        "features": [
            "Air cushioning technology",
            "Lightweight construction",
            "Breathable mesh upper",
            "Comfortable padded collar",
            "Durable rubber outsole"
        ],

        "specifications": {
            "material": "Mesh and synthetic leather",
            "sole": "Rubber",
            "closure": "Lace-up",
            "gender": "Unisex",
            "shoe_type": "Running",
            "weight": "Approx. 300g per shoe"
        },

        "colors": ["Black", "White", "Red"],
        "sizes": [39, 40, 41, 42, 43],

        "warranty": "30 days manufacturing defect warranty",
        "return_policy": "7 days return if unused",
        "delivery": "2-5 business days",

        "package_contents": [
            "1 pair of Nike shoes",
            "Original shoe box"
        ],

        "rating": 4.5,
        "reviews": 125,
        "tags": ["sports", "running", "casual", "fashion"]
    },

    {
        "id": 2,
        "sku": "DELL-INS15-002",
        "name": "Dell Inspiron 15",
        "category": "Laptop",
        "subcategory": "Personal Laptop",
        "brand": "Dell",
        "model": "Inspiron 15",
        "price": 85000,
        "discount_price": 79999,
        "currency": "NPR",
        "stock": 10,
        "availability": "In Stock",

        "description": "Dell Inspiron 15 is a versatile laptop suitable for students, office workers, programming, browsing and everyday multitasking.",

        "features": [
            "Intel Core i5 processor",
            "Full HD display",
            "Fast SSD storage",
            "Comfortable keyboard",
            "Wi-Fi connectivity",
            "Built-in webcam"
        ],

        "specifications": {
            "processor": "Intel Core i5",
            "ram": "8GB DDR4",
            "storage": "512GB SSD",
            "display": "15.6 inch Full HD",
            "graphics": "Integrated Intel Graphics",
            "operating_system": "Windows 11",
            "battery": "3-cell battery",
            "connectivity": ["Wi-Fi", "Bluetooth"],
            "ports": ["USB-A", "USB-C", "HDMI", "Audio Jack"],
            "weight": "Approx. 1.65 kg"
        },

        "colors": ["Silver", "Black"],

        "warranty": "1 year manufacturer warranty",
        "return_policy": "7 days replacement policy",
        "delivery": "2-5 business days",

        "package_contents": [
            "Dell Inspiron 15 Laptop",
            "Power Adapter",
            "User Manual",
            "Warranty Card"
        ],

        "rating": 4.4,
        "reviews": 98,
        "tags": ["laptop", "student", "office", "programming"]
    },

    {
        "id": 3,
        "sku": "APL-IP15-003",
        "name": "iPhone 15",
        "category": "Smartphone",
        "subcategory": "Mobile Phone",
        "brand": "Apple",
        "model": "iPhone 15",
        "price": 120000,
        "discount_price": 115000,
        "currency": "NPR",
        "stock": 9,
        "availability": "In Stock",

        "description": "Apple iPhone 15 is a premium smartphone featuring an advanced camera system, powerful processor and high-quality display.",

        "features": [
            "Dynamic Island",
            "Advanced dual-camera system",
            "USB-C connectivity",
            "Face ID security",
            "OLED display",
            "5G connectivity"
        ],

        "specifications": {
            "processor": "A16 Bionic",
            "ram": "6GB",
            "storage": "128GB",
            "display": "6.1 inch OLED",
            "main_camera": "48MP",
            "front_camera": "12MP",
            "battery": "3349mAh",
            "operating_system": "iOS",
            "connectivity": ["5G", "Wi-Fi", "Bluetooth"],
            "sim": "Dual SIM support"
        },

        "colors": ["Black", "Blue", "Pink", "Green", "Yellow"],
        "storage_options": ["128GB", "256GB", "512GB"],

        "warranty": "1 year manufacturer warranty",
        "return_policy": "7 days replacement subject to conditions",
        "delivery": "2-5 business days",

        "package_contents": [
            "iPhone 15",
            "USB-C Charging Cable",
            "Documentation"
        ],

        "rating": 4.8,
        "reviews": 210,
        "tags": ["apple", "iphone", "smartphone", "camera"]
    },

    {
        "id": 4,
        "sku": "AD-HOOD-004",
        "name": "Adidas Hoodie",
        "category": "Clothing",
        "subcategory": "Winter Wear",
        "brand": "Adidas",
        "model": "Classic Hoodie",
        "price": 5500,
        "discount_price": 4999,
        "currency": "NPR",
        "stock": 15,
        "availability": "In Stock",

        "description": "A comfortable casual hoodie suitable for daily wear, travel and cold weather.",

        "features": [
            "Soft fabric",
            "Adjustable hood",
            "Front kangaroo pocket",
            "Ribbed cuffs",
            "Comfortable regular fit"
        ],

        "specifications": {
            "material": "Cotton and polyester blend",
            "fit": "Regular fit",
            "sleeve": "Full sleeve",
            "gender": "Unisex",
            "neck": "Hooded"
        },

        "colors": ["Black", "Grey", "Blue"],
        "sizes": ["S", "M", "L", "XL", "XXL"],

        "warranty": "No manufacturer warranty",
        "return_policy": "7 days return if unused with tags",
        "delivery": "2-5 business days",

        "package_contents": ["1 Adidas Hoodie"],

        "rating": 4.6,
        "reviews": 75,
        "tags": ["hoodie", "winter", "fashion", "casual"]
    },

    {
        "id": 5,
        "sku": "SONY-XM5-005",
        "name": "Sony WH-1000XM5",
        "category": "Headphones",
        "subcategory": "Wireless Headphones",
        "brand": "Sony",
        "model": "WH-1000XM5",
        "price": 42000,
        "discount_price": 39999,
        "currency": "NPR",
        "stock": 7,
        "availability": "In Stock",

        "description": "Premium wireless headphones designed for immersive listening, travel and work with active noise cancellation.",

        "features": [
            "Active Noise Cancellation",
            "Wireless Bluetooth connection",
            "Built-in microphone",
            "Touch controls",
            "Quick charging",
            "Comfortable ear cushions"
        ],

        "specifications": {
            "type": "Over-ear",
            "connectivity": "Bluetooth 5.2",
            "battery_life": "Up to 30 hours",
            "charging": "USB-C",
            "noise_cancellation": True,
            "microphone": True,
            "weight": "Approx. 250g"
        },

        "colors": ["Black", "Silver"],

        "warranty": "1 year manufacturer warranty",
        "return_policy": "7 days replacement subject to conditions",
        "delivery": "2-5 business days",

        "package_contents": [
            "Sony Headphones",
            "USB-C Cable",
            "Headphone Case",
            "Audio Cable"
        ],

        "rating": 4.9,
        "reviews": 185,
        "tags": ["headphones", "music", "wireless", "noise cancellation"]
    }
]


@tool
def search_products(query: str) -> str:
    """Search the store product catalog by name, brand, category, subcategory or tags. Returns matching products with price, stock, specs, warranty and delivery info."""
    q = query.strip().casefold()
    if not q:
        return "Please enter a product name."

    matches = []
    for product in product_data:
        haystack = " ".join(
            [
                product.get("name", ""),
                product.get("brand", ""),
                product.get("category", ""),
                product.get("subcategory", ""),
                product.get("model", ""),
                " ".join(product.get("tags", [])),
            ]
        ).casefold()
        if q in haystack:
            matches.append(product)

    if not matches:
        return "Sorry, product not found."

    return json.dumps(matches, ensure_ascii=False, indent=2)


agent = create_agent(
    model=llm,
    tools=[search_products],
    system_prompt=SYSTEM_PROMPT,
)

def extract_reply_text(message) -> str:
    """Safely extract readable text from the final agent message."""
    text = getattr(message, "text", None)
    if isinstance(text, str) and text.strip():
        return text.strip()

    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(p for p in parts if p).strip()
    return str(content)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Please enter a message."}), 400

    history = session.get("chat_history", [])
    history.append({"role": "user", "content": user_message})

    try:
        response = agent.invoke({"messages": history})
        last_message = response["messages"][-1]
        reply_text = extract_reply_text(last_message)

        history.append({"role": "assistant", "content": reply_text})
        # Keep the last 20 messages to bound session cookie size
        session["chat_history"] = history[-20:]

        return jsonify({"reply": reply_text})
    except Exception as exc:
        # Remove the failed user turn so history stays consistent
        history.pop()
        session["chat_history"] = history[-20:]
        return jsonify({"error": f"Unable to generate response: {exc}"}), 500


@app.route("/api/reset", methods=["POST"])
def reset_chat():
    session.pop("chat_history", None)
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)