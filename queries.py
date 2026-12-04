from database import get_connection
from tabulate import tabulate

import textwrap
import shutil
import html

def search_interests(filters, user_id):

    query = """
        SELECT
            i.interest_id,
            i.interest_title,
            i.interest_type,
            i.interest_text,
            i.budget,
            i.popularity,
            l.city,
            l.country

        FROM interest i

        JOIN location l
            ON i.location_id = l.location_id

        JOIN trafficseasons ts
            ON i.traffic_seasons = ts.season_id

        WHERE 1=1
    """

    params = []

    # Budget filter
    if filters.get("budget"):
        query += """
            AND LOWER(TRIM(i.budget)) = LOWER(%s)
        """
        params.append(filters["budget"].strip())

    # Interest type filter
    if filters.get("interest_type"):
        query += """
            AND LOWER(TRIM(i.interest_type)) = LOWER(%s)
        """
        params.append(filters["interest_type"].strip())

    # Country filter
    if filters.get("country"):
        query += """
            AND LOWER(TRIM(l.country)) = LOWER(%s)
        """
        params.append(filters["country"].strip())

    # City filter
    if filters.get("city"):
        query += """
            AND LOWER(TRIM(l.city)) = LOWER(%s)
        """
        params.append(filters["city"].strip())

    # Season and month filtering
    season = filters.get("season")
    month = filters.get("month")

    season_columns = {
        "low": "low_season",
        "medium": "medium_season",
        "high": "high_season"
    }

    if season:

        season_column = season_columns[season.lower()]

        if month:
            query += f"""
                AND POSITION(%s IN ts.{season_column}) > 0
            """
            params.append(f"'{month.strip().title()}'")

        else:
            query += f"""
                AND ts.{season_column} IS NOT NULL
                AND TRIM(ts.{season_column}) NOT IN ('', '[]')
            """

    elif month:

        query += """
            AND (
                POSITION(%s IN ts.low_season) > 0
                OR POSITION(%s IN ts.medium_season) > 0
                OR POSITION(%s IN ts.high_season) > 0
            )
        """

        month_value = f"'{month.strip().title()}'"

        params.extend([
            month_value,
            month_value,
            month_value
        ])

    # Sort by popularity (stored as TEXT)
    query += """
        ORDER BY
            CASE LOWER(TRIM(i.popularity))
                WHEN 'high' THEN 3
                WHEN 'medium' THEN 2
                WHEN 'low' THEN 1
                ELSE 0
            END DESC

        LIMIT 10
    """

    # Execute query
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(query, params)
            results = cur.fetchall()

            if results:
                interest_id = results[0][0]

                insert_query = """
                    INSERT INTO user_interest (user_id, interest_id)
                    VALUES (%s, %s)
                """

                cur.execute(insert_query, (user_id, interest_id))

        conn.commit()
            

    # Display results
    if results:

        headers = [
            "ID",
            "Attraction",
            "Type",
            "Description",
            "Budget",
            "Popularity",
            "City",
            "Country"
        ]

        print("\nMATCHING TOURIST ATTRACTIONS\n")

        print(
            tabulate(
                results,
                headers=headers,
                tablefmt="github"
            )
        )

    else:
        print("\nNo matching attractions found.")

    return results
