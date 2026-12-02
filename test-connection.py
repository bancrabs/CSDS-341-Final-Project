from database import get_connection

try:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            print(cur.fetchone())

    print("Successfully connected to Neon!")

except Exception as e:
    print("Connection failed:")
    print(e)