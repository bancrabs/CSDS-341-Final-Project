import re


MONTHS = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]

INTEREST_TYPES = {
    "see": ["see", "sightseeing", "sights", "landmarks",
            "monuments", "museums", "architecture", "view"],
    "do": ["do", "activities", "activity", "adventure",
           "sport", "sports", "cycling", "hiking"],
    "eat": ["eat", "food", "restaurant", "restaurants",
            "dining", "cuisine", "foodie"],
    "drink": ["drink", "drinks", "bars", "bar", "pub", "pubs",
              "cocktails", "nightlife"]
}

BUDGET_KEYWORDS = {
    "low": ["cheap", "cheapest", "budget", "affordable",
            "inexpensive", "low-cost", "low budget"],
    "medium": ["moderate", "average", "mid-range",
               "medium budget"],
    "high": ["luxury", "expensive", "high-end",
             "premium", "high budget"]
}

SEASON_KEYWORDS = {
    "low": ["low season", "off-season", "off season"],
    "medium": ["medium season", "shoulder season"],
    "high": ["high season", "peak season"]
}


def extract_location(text):

    # Try to identify a city or country using the database
    from database import get_connection

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT DISTINCT city, country
                FROM location
            """)

            locations = cur.fetchall()

    text_lower = text.lower()

    city = None
    country = None

    # Match the longest location names first
    for db_city, db_country in sorted(
        locations,
        key=lambda x: max(len(x[0]), len(x[1])),
        reverse=True
    ):

        if db_city.lower() in text_lower:
            city = db_city

        if db_country.lower() in text_lower:
            country = db_country

    return city, country


def parse_natural_language(user_input):

    text = user_input.lower()

    filters = {
        "budget": None,
        "interest_type": None,
        "country": None,
        "city": None,
        "season": None,
        "month": None
    }

    # Extract budget
    for budget, keywords in BUDGET_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            filters["budget"] = budget
            break

    # Extract interest type
    for interest_type, keywords in INTEREST_TYPES.items():
        if any(keyword in text for keyword in keywords):
            filters["interest_type"] = interest_type
            break

    # Extract season
    for season, keywords in SEASON_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            filters["season"] = season
            break

    # Extract month
    for month in MONTHS:
        if month.lower() in text:
            filters["month"] = month
            break

    # Extract city and country from database
    city, country = extract_location(user_input)

    filters["city"] = city
    filters["country"] = country

    return filters


def natural_language_search(user_id):

    print("\n" + "=" * 45)
    print("NATURAL LANGUAGE SEARCH")
    print("=" * 45)

    print(
        "\nDescribe the attractions or experience "
        "you are looking for."
    )

    user_input = input("\nYour search: ").strip()

    if not user_input:
        print("\nNo search entered.")
        return

    filters = parse_natural_language(user_input)

    print("\nINTERPRETED SEARCH PREFERENCES")
    print("-" * 45)

    for key, value in filters.items():
        print(f"{key.replace('_', ' ').title():18}: {value or 'Any'}")

    # Import here to reuse the existing search function
    from queries import search_interests

    search_interests(filters)