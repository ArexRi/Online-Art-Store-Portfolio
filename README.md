# Custom Print Store/Gallery Website
The purpose of this project was to create a full-stack e-commerce website to sell prints, maintain inventory and to act as an organized digital portfolio.
## Tech Stack
* **Backend:** python (CRUD model), fastapi, and Uvicorn
* **Databases:** PostgreSQL (constructed using pgadmin)
* **Frontend:** HTML, CSS3, Jinja2 Templates
* **Security:** Python-dotenv (Environment variable isolation)
## Security/Architecture Best Practice
* **Credential Masking:** All local ports, database strings, and passwords are abstracted out in a hidden .env file to prevent credential leaks
* **Relational Database Design:** Multiple table layout allows for many-to-many relationships for efficient artwork tagging and organization
## Setting up and Installation
* **Clone This Repository**
  https://github.com/ArexRi/Online-Art-Store-Portfolio.git
* **Creating a local PostgreSQL Database:** Run contents of SQL Schema in pgadmin or use the blue print:
    psql -d artstore -f schema.sql
* **Activate Virtual Environment and Run Dependencies:**
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
## Next Steps
* **Tweak Search Function in Gallery Page:** Felxible tag to print feature isn't complete
* **Implement User Shopping Carts and Checkout:**
* **Finalize page animations and designes:**
