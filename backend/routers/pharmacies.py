from fastapi import APIRouter
from backend.db import get_connection

router = APIRouter(
    prefix="/pharmacies",
    tags=["pharmacies"]
)

@router.get("/nearest")
def nearest(lat: float, lon: float, limit: int = 5):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
        SELECT
            name,
            ST_Distance(
                geom::geography,
                ST_SetSRID(ST_Point(%s, %s), 4326)::geography
            ) AS dist_m,
            ST_X(geom::geometry) AS lon,
            ST_Y(geom::geometry) AS lat
        FROM pharmacies
        ORDER BY dist_m
        LIMIT %s;
    """

    cur.execute(sql, (lon, lat, limit))
    rows = cur.fetchall()

    result = [
        {
            "name": r[0],
            "distance": r[1],
            "lon": r[2],
            "lat": r[3],
        }
        for r in rows
    ]

    cur.close()
    conn.close()
    return result

@router.get("/all")
def get_all():
    conn = get_connection()
    cur = conn.cursor()

    sql = """
        SELECT name,
               ST_X(geom::geometry) AS lon,
               ST_Y(geom::geometry) AS lat
        FROM pharmacies;
    """
    cur.execute(sql)
    rows = cur.fetchall()

    result = [
        {"name": r[0], "lon": r[1], "lat": r[2]}
        for r in rows
    ]

    cur.close()
    conn.close()
    return result