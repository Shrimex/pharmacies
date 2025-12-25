import requests
import psycopg2

query = """
[out:json];
area["name"="Тульская область"]["admin_level"="4"]->.reg;

(
  node["amenity"="pharmacy"](area.reg);
  node["healthcare"="pharmacy"](area.reg);
  node["shop"="chemist"](area.reg);
  node["healthcare"="dispensary"](area.reg);
  way["amenity"="pharmacy"](area.reg);
  way["shop"="chemist"](area.reg);
  way["healthcare"="pharmacy"](area.reg);
  relation["amenity"="pharmacy"](area.reg);
);
out center;
"""

response = requests.get("https://overpass-api.de/api/interpreter", params={'data': query})
data = response.json()
print(f"Объектов найдено: {len(data['elements'])}")

conn = psycopg2.connect(
    dbname="geo_project",
    user="admin",
    password="1",
    host="localhost",
    port=5433
)
cur = conn.cursor()

cur.execute("TRUNCATE TABLE pharmacies;")

count = 0
for el in data["elements"]:

    tags = el.get("tags", {})
    name = (
        tags.get("name") or
        tags.get("brand") or
        tags.get("operator") or
        "Аптека"
    )

    lon = el.get("lon") or el.get("center", {}).get("lon")
    lat = el.get("lat") or el.get("center", {}).get("lat")

    if lon is None or lat is None:
        continue

    cur.execute("""
        INSERT INTO pharmacies (name, address, geom)
        VALUES (%s, NULL, ST_SetSRID(ST_Point(%s, %s), 4326))
    """, (name, lon, lat))
    count += 1

conn.commit()
cur.close()
conn.close()

print(f"Загружено аптек: {count}")