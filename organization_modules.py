import os
import httpx
from dotenv import load_dotenv
import base64

load_dotenv()

LUMAPRINTS_API_KEY = os.getenv("LUMAPRINTS_API_KEY")
LUMAPRINTS_SECRET_KEY = os.getenv("LUMAPRINTS_SECRET_KEY")
LUMAPRINTS_API_URL = os.getenv("LUMAPRINTS_API_URL")
LUMAPRINTS_STORE_ID = os.getenv("LUMAPRINTS_STORE_ID")

#Returns the Gallery in a list ordered by most prints sold
def Hottest_prints(Gallery_dict):
    count_list = []
    for item in Gallery_dict:
        count = int(item["print count"])
        count_list.append(count)
    count_list.sort(reverse=True)

    copy_dict = Gallery_dict
    Hottest_prints = []
    for count in count_list:
        for item in copy_dict:
            if int(item["print count"]) == count and item not in Hottest_prints:
                Hottest_prints.append(item)
    return Hottest_prints[:6]

#Filters and returns the Gallery in a list ordered from recent to oldest based on the date of the print
def newest_prints(Gallery_dict):
    date_list = []
    for item in Gallery_dict:
        date = item["date"]
        date_list.append(date)
    ordered_dates = sorted(date_list, reverse=True)
    ordered_inventory = []
    for date in ordered_dates:
        for item in Gallery_dict:
            if item["date"] == date and item not in ordered_inventory:
                ordered_inventory.append(item)
    return ordered_inventory[:6]

#Takes a query and a Gallery list and returns a filtered list of prints with tags, titles, or descriptions matching the query
def search_prints(Gallery_dict, tag_dict, query: str):
    if not query:
        return Gallery_dict
    filtered_gallery = []
    if query:
        for artwork in Gallery_dict:
            if query.lower() in artwork["title"].lower() or query.lower() in artwork["description"].lower():
                filtered_gallery.append(artwork)
        for tag in tag_dict:
            if query.lower() in tag and tag[query.lower()] == True:
                for print in Gallery_dict:
                    if print["id"] == tag["print id"]:
                        filtered_gallery.append(print)
    return filtered_gallery

#Lumaprints Fullfillment helper function to send a request to the Lumaprints API to create a new order
async def submit_order_to_lumaprints(order_id: int, customer_data: dict, items: list):
    
    print("Using API Key:", LUMAPRINTS_API_KEY[:4] + "****" if LUMAPRINTS_API_KEY else "NONE")
    #formated key
    credentials = f'{LUMAPRINTS_API_KEY}:{LUMAPRINTS_SECRET_KEY}'
    encoded_bytes = base64.b64encode(credentials.encode("utf-8"))
    base64_credentials = encoded_bytes.decode("utf-8")
    
    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    
    #extract 
    formatted_order_items = []
    for idx, item in enumerate(items, start=1):
        image_url = item.get("image_url")
        
        # Check if the URL is valid before creating the item payload
        if not image_url or not image_url.startswith("http"):
            print(f"Warning: Invalid image URL for order {order_id}, item {idx}: {image_url}")
            return None
            
        formatted_order_items.append({
            "externalItemId": str(idx),
            "subcategoryId": item.get("subcategoryId", 103001),
            "quantity": item.get("quantity", 1),
            "width": item.get("width", 8),
            "height": item.get("height", 10),
            "file": {
                "imageUrl": image_url
            },
            "orderItemOptions": [
                39
            ]
        })
    
    full_name = customer_data.get("name", "Valued Customer").strip().split(" ", 1)
    first_name = full_name[0]
    last_name = full_name[1] if len(full_name) > 1 else ""
    
    payload = {
        "externalId": str(order_id),
        "storeId": LUMAPRINTS_STORE_ID,
        "shippingMethod": "usps_ground_advantage",
        "productionTime": "regular",
        "recipient": {
            "firstName": first_name,
            "lastName": last_name,
            "addressLine1": customer_data.get("address_line_1"),
            "addressLine2": customer_data.get("address_line_2", ""),
            "city": customer_data.get("city"),
            "state": customer_data.get("state"),
            "zipCode": customer_data.get("postal_code"),
            "country": customer_data.get("country"),
            "phone": customer_data.get("phone", "000-000-0000"),
            #"order": "hold"
        },
        "orderItems": formatted_order_items
    }
    
    #auth = httpx.BasicAuth(username=LUMAPRINTS_API_KEY, password=LUMAPRINTS_SECRET_KEY)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                LUMAPRINTS_API_URL.rstrip('/'),
                headers=headers,  
                json=payload,
                )
            response.raise_for_status()
            print(f"Successfully submitted order {order_id} to Lumaprints. Response: {response.json()}")
            return response.json()
        except httpx.HTTPStatusError as e:
            print(f"Lumaprints HTTP error {e.response.status_code} for order {order_id}: {e.response.text}")
            return None
        except httpx.RequestError as e:
            print(f"Lumaprints connection error for order {order_id}: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error while submitting order {order_id} to Lumaprints: {e}")
            return None
