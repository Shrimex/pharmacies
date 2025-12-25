import json
from fastapi import APIRouter
from backend.db import get_connection

router = APIRouter(
    prefix="/districts",
    tags=["districts"]
)


@router.get("/heatmap")
def districts_heatmap():
    conn = get_connection()
    cur = conn.cursor()

    sql = """
        SELECT
            d.id,
            d.name,
            ST_AsGeoJSON(d.geom)::text AS geom_geojson,
            COUNT(p.*) AS pharmacies_count,
            ST_Area(d.geom::geography) / 1000000.0 AS area_km2
        FROM districts d
        LEFT JOIN pharmacies p
            ON ST_Contains(d.geom, p.geom::geometry)
        GROUP BY d.id, d.name, d.geom
        ORDER BY d.name;
    """

    cur.execute(sql)
    rows = cur.fetchall()

    features = []
    for row in rows:
        district_id = row[0]
        name = row[1]
        geom_json = row[2]
        count = row[3]
        area_km2 = row[4] if row[4] is not None else 0.0
        density = (count / area_km2) if area_km2 and area_km2 > 0 else 0.0

        features.append({
            "type": "Feature",
            "geometry": json.loads(geom_json),
            "properties": {
                "id": district_id,
                "name": name,
                "pharmacies_count": int(count),
                "area_km2": area_km2,
                "density": density
            }
        })

    cur.close()
    conn.close()

    return {
        "type": "FeatureCollection",
        "features": features
    }