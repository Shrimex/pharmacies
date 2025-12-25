import json
import psycopg2

GEOJSON_PATH = "export.geojson"

with open(GEOJSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

conn = psycopg2.connect(
    dbname="geo_project",
    user="admin",
    password="1",
    host="localhost",
    port=5433
)
cur = conn.cursor()

cur.execute("TRUNCATE TABLE districts;")

inserted = 0

for feature in data["features"]:
    geom = feature.get("geometry")
    props = feature.get("properties", {})

    if geom is None:
        continue

    geom_type = geom.get("type")
    if geom_type not in ("Polygon", "MultiPolygon"):
        continue

    name = (
        props.get("name")
        or props.get("name:ru")
        or props.get("official_name")
        or "Без названия"
    )

    geom_json = json.dumps(geom)

    cur.execute(
        """
        INSERT INTO districts (name, geom)
        VALUES (%s, ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326));
        """,
        (name, geom_json)
    )
    inserted += 1

conn.commit()
cur.close()
conn.close()

print(f"Загружено полигонов районов: {inserted}")