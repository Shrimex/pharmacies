import psycopg2

def get_connection():
    return psycopg2.connect(
        dbname="geo_project",
        user="admin",
        password="1",
        host="localhost",
        port=5433
    )