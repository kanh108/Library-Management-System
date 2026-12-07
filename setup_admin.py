import os
import mysql.connector
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv
load_dotenv()

db=mysql.connector.connect(
    host=os.getenv("DB_HOST","localhost"), port=int(os.getenv("DB_PORT","3306")),
    user=os.getenv("DB_USER","root"), password=os.getenv("DB_PASSWORD",""),
    database=os.getenv("DB_NAME","library_db")
)
cur=db.cursor()
cur.execute("SELECT COUNT(*) FROM admins WHERE username='admin'")
if cur.fetchone()[0] == 0:
    cur.execute("INSERT INTO admins(username,password_hash,full_name) VALUES(%s,%s,%s)",
                ("admin",generate_password_hash("Admin@123"),"Library Administrator"))
    db.commit()
    print("Demo admin created: username=admin, password=Admin@123")
else:
    print("Admin account already exists.")
cur.close(); db.close()
