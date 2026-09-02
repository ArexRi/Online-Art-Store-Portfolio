from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Query, APIRouter
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from organization_modules import newest_prints, Hottest_prints, search_prints, submit_order_to_lumaprints
import psycopg2
from psycopg2.extras import RealDictCursor
import time
import httpx
import os
from dotenv import load_dotenv
import stripe
from pathlib import Path

load_dotenv()  # Load environment variables from .env file

router = APIRouter()

app = FastAPI()

# Configure Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

BASE_DIR = Path(__file__).resolve().parent

# Tell FastAPI where to find your CSS/Images and HTML templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class Print(BaseModel):
    title: str
    Artist: str
    Tags: list[str]
    description: Optional[str] = None
    print_count: Optional[int] = None
    price: float
    tax: Optional[float] = None
    id: int
    image: Optional[str] = None
    date: Optional[str] = None

#Data Structures expected from frontend
class CartItem(BaseModel):
    id: int
    variant_id: int
    title: str
    size: str
    image: str
    price: float
    quantity: int

class CartPayLoad(BaseModel):
    items: list[CartItem]

#Get fresh database connection for each request to avoid connection issues
def get_db():
    return psycopg2.connect(
        host=os.getenv('DB_HOST'),
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        cursor_factory=RealDictCursor
    )

#Database inventory
def fetch_inventory():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""Select * from products""")
        gallery = cursor.fetchall()
        cursor.execute("""Select * from tags""")
        tag_dict = cursor.fetchall()
        cursor.execute("""Select * from product_variants""")
        variant_gallery = cursor.fetchall()
    return gallery, tag_dict, variant_gallery

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "font-src 'self' https://fonts.gstatic.com https://use.fontawesome.com;"
    )
    return response

#Home Page
@app.get("/", response_class=HTMLResponse)
async def read_bang(request: Request):
    #newest_prints function returns 6 most recent prints made
    #hottest_rpints function returns 6 prints with the highest print count sold
    #print(newest_prints(gallery))
    gallery, _, _ = fetch_inventory()  # Refresh the inventory to ensure the latest data is used
    return templates.TemplateResponse(request, name = "home.html", context = {"newestprints": newest_prints(gallery), "hottestprints": Hottest_prints(gallery)})

#Gallery Page
@app.get("/gallery", response_class=HTMLResponse)
async def read_shop_index (request: Request, q: str = Query(None)):
    gallery, tag_dict, variant_gallery = fetch_inventory()
    #search_prints function defaults the entire gallery but filters when a query is provided
    return templates.TemplateResponse(request, name = "gallery.html", context = {"gallery": search_prints(gallery, tag_dict, q), "search_query": q or ""})

#Specific Print Page
@app.get("/gallery/{print_id}")
def read_print_by_id(request: Request, print_id: int):
    gallery, tag_dict, variant_gallery = fetch_inventory()
    if print_id not in [artwork["id"] for artwork in gallery]:
        raise HTTPException(status_code=404, detail="Print not found")
    print_data = next((item for item in gallery if item["id"] == print_id), None)
    variants = [item for item in variant_gallery if item["id"] == print_id]
    print(variants)
    return templates.TemplateResponse(request, name = "index.html", context = {"artwork": print_data, "variants": variants, "hottestprints": Hottest_prints(gallery)})

#Specifc Print Variant Page
@app.get("/gallery/{print_id}/{variant_id}")
def read_variant_by_id(request: Request, print_id: int, variant_id: int):
    gallery, tag_dict, variant_gallery = fetch_inventory()
    if print_id not in [artwork["id"] for artwork in gallery]:
        raise HTTPException(status_code=404, detail="Print not found")
    if variant_id not in [variant["variant_id"] for variant in variant_gallery]:
        raise HTTPException(status_code=404, detail="Variant not found")
    
    print_data = next((item for item in gallery if item["id"] == print_id), None)
    variant_data = next((item for item in variant_gallery if item["variant_id"] == variant_id), None)
    variants = [item for item in variant_gallery if item["id"] == print_id]
    
    return templates.TemplateResponse(request, name = "variant.html", context = {"artwork": print_data,"variant": variant_data, "variants": variants, "hottestprints": Hottest_prints(gallery)})

#Add to cart Page
@app.get("/cart", response_class=HTMLResponse)
def add_to_cart(request: Request):
    gallery, _, _ = fetch_inventory()  # Refresh the inventory to ensure the latest data is used
    return templates.TemplateResponse(request, name = "cart.html", context = {"gallery": gallery})

#Checkout Page
@app.get("/checkout-page")
async def render_checkout():
    """Serves your frontend checkout page."""
    return FileResponse(BASE_DIR / "templates" / "checkout.html")

@app.post("/create-checkout-session")
async def create_checkout_session(request: Request, payload: CartPayLoad):
    """
    Creates a Stripe Checkout Session and returns a redirect URL to Stripe's secure page.
    """
    try:
        line_items=[]
        for item in payload.items:
            line_items.append({
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': item.title,
                        'metadata': {
                            'print_id': item.id,
                            'variant_id': item.variant_id,
                            'size': item.size,
                        }
                    },
                    'unit_amount': int(item.price * 100),  # Stripe expects amount in cents
                },
                'quantity': item.quantity,
            })
        
        flat_shipping_fee = 700  # $7.00 in cents
        
        line_items.append({
            'price_data': {
                'currency': 'usd',
                'product_data': {
                    'name': 'Shipping Fee',
                    'description': 'Standard US/CA Shipping',
                },
                'unit_amount': flat_shipping_fee,
            },
            'quantity': 1,
        })

        base_url = str(request.base_url).rstrip('/')
        
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            #Require full shipping address (Name, street, city, state, zip code, etc)
            shipping_address_collection={
                'allowed_countries':['US', 'CA'],
            },
            #Force shipping address to be collected for physical goods
            billing_address_collection='required',
            #Collect phone number for delivery updates
            phone_number_collection={
                'enabled':True,
            },
            # Redirect targets after payment attempt
            success_url=f'{base_url}/success?session_id={{CHECKOUT_SESSION_ID}}',
            cancel_url=f'{base_url}/cart',
        )
        # Return the redirect URL to the frontend
        return {"url": session.url}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/success")
async def payment_success(request: Request, session_id:Optional[str] = None):
    # Guard against missing session_id (e.g., if accessed directly)
    if not session_id:
        return FileResponse(BASE_DIR / "templates" / "success.html")
    
    conn = None
    db_cursor = None
    
    try:
        conn = get_db()
        db_cursor = conn.cursor()
        #Prevent duplicate order entries by checking if the session_id already exists in the database
        db_cursor.execute("""SELECT * FROM orders WHERE stripe_session_id = %s;""", (session_id,))
        if db_cursor.fetchone():
            return FileResponse(BASE_DIR / "templates" / "success.html")
        
        #Retrieve session from Stripe and gather customer/shipping information
        session = stripe.checkout.Session.retrieve(
            session_id,
            expand=['line_items.data.price.product', 'customer_details']
        )
        #Ensure payment was actually completed before updating database
        if session.payment_status != 'paid':
            raise HTTPException(status_code=400, detail="Payment not completed")

        
        # Safely extract customer name and email
        customer_details = getattr(session, 'customer_details', None)
        shipping_details = getattr(session, 'shipping_details', None)
        #Full name from customer_details or shipping_details, fallback to 'Valued Customer' if not available
        full_name = 'Valued Customer'
        if shipping_details and getattr(shipping_details, 'name', None):
            full_name = shipping_details.name
        elif customer_details and getattr(customer_details, 'name', None):
            full_name = customer_details.name
        
        #Customer email from customer_details or shipping_details, fallback to empty string if not available
        customer_email = getattr(customer_details, 'email', '') or ''
        #Customer phone number from customer_details or shipping_details, fallback to empty string if not available
        customer_phone = (getattr(customer_details, 'phone', '') or (getattr(shipping_details, 'phone', '') or '000-000-0000'))
        # Try extracting shipping address from shipping_details first, then fallback to customer_details if shipping is not available
        addr = (getattr(shipping_details, 'address', None) or (getattr(customer_details, 'address', None) if customer_details else None))
        #Fall back to empty address fields if neither shipping nor billing address is available
        customer_dict = {
            "name": full_name,
            "address_line_1": getattr(addr, 'line1', '') if addr else '',
            "address_line_2": getattr(addr, 'line2', '') if addr else '',
            "city": getattr(addr, 'city', '') if addr else '',
            "state": getattr(addr, 'state', '') if addr else '',
            "postal_code": getattr(addr, 'postal_code', '') if addr else '',
            "country": getattr(addr, 'country', '') if addr else '',
            "phone": customer_phone
        }
        
        formatted_address = f"{customer_dict['address_line_1']} {customer_dict['address_line_2']}, {customer_dict['city']}, {customer_dict['state']} {customer_dict['postal_code']}".strip()

        print(formatted_address)
        
        stripe_customer_id = session.customer or ' '
        db_cursor.execute("""INSERT INTO customers (name, email, address, stripe_customer_id) VALUES (%s, %s, %s, %s) RETURNING ID;""", 
                          (full_name, customer_email, formatted_address, stripe_customer_id)) 
        customer_id = db_cursor.fetchone()['id']

        db_cursor.execute("""INSERT INTO orders (customer_id, stripe_session_id, total_paid, fulfillment_status) VALUES (%s, %s, %s, 'pending')RETURNING ID;""",
                           (customer_id, session.id, session.amount_total / 100))  # Stripe amount is in cents
        order_id = db_cursor.fetchone()['id']  # Safely extract order_id from the returned row
        
        gallery, tag_dict, variants = fetch_inventory()
        lumaprints_items = []
        
        if session.line_items and session.line_items.data:
            for item in session.line_items.data:
                print_title = item.description or "Unknown Title"
                #Skip shipping fee item when processing order items
                if print_title == "Shipping Fee":
                    continue
                quantity_bought = item.quantity
                unit_price = item.price.unit_amount / 100  # Convert cents to dollars
                
                #Extract metadata for product ids
                product_obj = getattr(item.price, 'product', None)
                metadata = getattr(product_obj, 'metadata', {}) if product_obj else {}
                #Safely parse ids and size with fallbacks
                print_id = int(metadata.get('print_id', 0)) if isinstance(metadata, dict) else getattr(metadata, 'print_id', 0)
                variant_id = int(metadata.get('variant_id', 0)) if isinstance(metadata, dict) else getattr(metadata, 'variant_id', 0)
                size = str(metadata.get('size', 'Unknown Size')) if isinstance(metadata, dict) else getattr(metadata, 'size', 'Unknown Size')
                
                db_cursor.execute("""UPDATE products SET "print count" = "print count" + %s WHERE id = %s;""",
                                   (quantity_bought, print_id))
                
                db_cursor.execute("""INSERT INTO order_items (order_id, artwork_id, variant_id, print_title, variant_size, quantity, unit_price) VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                                   (order_id, print_id, variant_id, print_title, size, quantity_bought, unit_price))
                
                #Find relative image path
                fulfillment_url = next(
                    (
                        artwork.get("image")
                        for artwork in variants if int(artwork["variant_id"]) == int(variant_id)
                        ),
                    None
                )
                #Extract height and width
                dimensions = [int(dim) for dim in size.split("x")]
                width = dimensions[0]
                height = dimensions[1]
                #Prepare items for Lumaprints API
                lumaprints_items.append({
                    "sku": f"Print={print_id}",
                    "width": width,
                    "height": height,
                    "variant_id": str(variant_id),
                    "quantity": quantity_bought,
                    "image_url": fulfillment_url,
                    "subcategoryId": 103001
                })
        
        #Commit database changes and close cursor
        conn.commit()
        print(lumaprints_items)
        #Call Lumaprints API to fulfill the order
        if lumaprints_items:
            try:
                await submit_order_to_lumaprints(order_id, customer_dict, lumaprints_items)
            except Exception as e:
                print(f"Error submitting order to Lumaprints for order {order_id}: {e}")

        #Refresh in-memory gallery list so website updates without refreshing the whole server
        return FileResponse(BASE_DIR / "templates" / "success.html")
    
        
    except Exception as e:
        if conn:
            conn.rollback()  # Rollback any changes if an error occurs
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if db_cursor:
            db_cursor.close()
        if conn:
            conn.close()  # Ensure the database connection is closed