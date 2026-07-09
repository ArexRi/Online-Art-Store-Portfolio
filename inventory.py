from typing import Optional
from fastapi import FastAPI, HTTPException, Request, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from organization_modules import newest_prints, Hottest_prints, search_prints, id_list
import psycopg2
from psycopg2.extras import RealDictCursor
import time
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

app = FastAPI()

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

while True:
    try:
        conn = psycopg2.connect(host = os.getenv('DB_HOST'), 
                                database = os.getenv('DB_NAME'), 
                                user = os.getenv('DB_USER'), 
                                password = os.getenv('DB_PASSWORD'), 
                                cursor_factory = RealDictCursor)
        cursor = conn.cursor()
        print("Database connection successful")
        break
    except Exception as error:
        print("Database connection failed")
        print("Error:", error)
        time.sleep(2)

#Practice data set before moving onto sql database. This is a list of dictionaries that represent prints in the gallery. Each dictionary contains information about a print, including its title, artist, tags, description, print count, price, tax, id, image filename, and date. This data can be used for testing and development purposes before integrating with a real database.
# Gallery_dict = [
#     {"title": "Batman", "Artist": "Bob Kane", "Tags": ["comic", "superhero"], "description": "A print of Batman", "print_count": 10, "price": 19.99, "tax": 1.99, "id": 0, "image": "Batman.jpeg", "date": "2024-06-01"},
#     {"title": "Superman", "Artist": "Jerry Siegel", "Tags": ["comic", "superhero"], "description": "A print of Superman", "print_count": 15, "price": 24.99, "tax": 2.49, "id": 1, "image": "Superman.jpeg", "date": "2024-06-02"},
#     {"title": "Spiderman", "Artist": "Stan Lee", "Tags": ["comic", "superhero"], "description": "A print of Spiderman", "print_count": 20, "price": 14.99, "tax": 1.49, "id": 2, "image": "Spiderman.jpeg", "date": "2024-06-03"},
#     {"title": "Denji and Reze Singing", "Artist": "Alex Li", "Tags": ["manga", "anime"], "description": "A print of Denji and Reze singing together", "print_count": 5, "price": 29.99, "tax": 2.99, "id": 3, "image": "Denji_and_Reze.jpeg", "date": "2024-06-04"},
#     {"title": "Demon Slayer", "Artist": "Koyoharu Gotouge", "Tags": ["manga", "anime"], "description": "A print of the main characters from Demon Slayer", "print_count": 8, "price": 34.99, "tax": 3.49, "id": 4, "image": "Demon_Slayer.jpeg", "date": "2024-06-05"},
#     {"title": "One Piece", "Artist": "Eiichiro Oda", "Tags": ["manga", "anime"], "description": "A print of the main characters from One Piece", "print_count": 12, "price": 39.99, "tax": 3.99, "id": 5, "image": "One_Piece.jpeg", "date": "2024-06-06"},
#     {"title": "Naruto", "Artist": "Masashi Kishimoto", "Tags": ["manga", "anime"], "description": "A print of the main characters from Naruto", "print_count": 18, "price": 24.99, "tax": 2.49, "id": 6, "image": "Naruto.jpeg", "date": "2024-06-07"},
#     {"title": "Attack on Titan", "Artist": "Hajime Isayama", "Tags": ["manga", "anime"], "description": "A print of the main characters from Attack on Titan", "print_count": 10, "price": 29.99, "tax": 2.99, "id": 7, "image": "Attack_on_Titan.jpeg", "date": "2024-06-08"},
#     {"title": "My Hero Academia", "Artist": "Kohei Horikoshi", "Tags": ["manga", "anime"], "description": "A print of the main characters from My Hero Academia", "print_count": 14, "price": 34.99, "tax": 3.49, "id": 8, "image": "My_Hero_Academia.jpeg", "date": "2024-06-09"},
# ]

#Database inventory
cursor.execute("""Select * from products""")
gallery = cursor.fetchall()

#Home Page
@app.get("/", response_class=HTMLResponse)
async def read_bang(request: Request):
    #newest_prints function returns 6 most recent prints made
    #hottest_rpints function returns 6 prints with the highest print count sold
    print(newest_prints(gallery))
    return templates.TemplateResponse(request, name = "home.html", context = {"newestprints": newest_prints(gallery), "hottestprints": Hottest_prints(gallery)})

#Gallery Page
@app.get("/gallery", response_class=HTMLResponse)
async def read_shop_index (request: Request, q: str = Query(None)):
    #search_prints function defaults the entire gallery but filters when a query is provided
    return templates.TemplateResponse(request, name = "gallery.html", context = {"gallery": search_prints(gallery, q), "search_query": q or ""})

#Specific Print Page
@app.get("/gallery/{print_id}")
def read_print_by_id(request: Request, print_id: int):
    if print_id not in id_list(gallery):
        raise HTTPException(status_code=404, detail="Print not found")
    print_data = next((item for item in gallery if item["id"] == print_id), None)
    return templates.TemplateResponse(request, name = "index.html", context = {"artwork": print_data, "hottestprints": Hottest_prints(gallery)})