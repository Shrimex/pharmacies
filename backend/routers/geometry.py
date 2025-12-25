import json
from fastapi import APIRouter, Body
from backend.db import get_connection

router = APIRouter(
    prefix="/geometry",
    tags=["geometry"]
)


@router.post("/area")
def calc_area(geometry: dict = Body(...)):
    geom_json = json.dumps(geometry, ensure_ascii=False)

    conn = get_connection()
    cur = conn.cursor()

    sql = """
        SELECT
            ST_Area(
                ST_SetSRID(
                    ST_GeomFromGeoJSON(%s),
                    4326
                )::geography
            ) AS area_m2;
    """
    cur.execute(sql, (geom_json,))
    area_m2 = cur.fetchone()[0]

    cur.close()
    conn.close()

    return {
        "area_m2": area_m2,
        "area_km2": area_m2 / 1_000_000.0
    }