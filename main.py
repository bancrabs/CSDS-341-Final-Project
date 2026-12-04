from database import get_connection
from queries import search_interests
from natural_search import natural_language_search

def login():

    print("\n==============================")
    print(" EUROPE TOURISM RECOMMENDER")
    print("==============================")

    while True:

        print("\n1. Log in")
        print("2. Create new user")
        print("3. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":

            try:
                user_id = int(input("Enter your user ID: "))

            except ValueError:
                print("Please enter a numeric user ID.")
                continue

            with get_connection() as conn:
                with conn.cursor() as cur:

                    cur.execute(
                        """
                        SELECT user_id
                        FROM user_info
                        WHERE user_id = %s
                        """,
                        (user_id,)
                    )

                    result = cur.fetchone()

            if result:
                print(f"\nWelcome back, user {user_id}!")
                return user_id

            print("User ID not found.")

        elif choice == "2":

            try:
                user_id = int(input("Choose a new user ID: "))

            except ValueError:
                print("Please enter a numeric user ID.")
                continue

            with get_connection() as conn:
                with conn.cursor() as cur:

                    cur.execute(
                        """
                        SELECT user_id
                        FROM user_info
                        WHERE user_id = %s
                        """,
                        (user_id,)
                    )

                    if cur.fetchone():
                        print("That user ID already exists.")
                        continue

                    cur.execute(
                        """
                        INSERT INTO user_info (user_id)
                        VALUES (%s)
                        """,
                        (user_id,)
                    )

            print("New user created!")
            return user_id

        elif choice == "3":

            print("Goodbye!")
            raise SystemExit

        else:
            print("Invalid choice.")


def get_optional_input(prompt, valid_options=None):

    while True:

        value = input(prompt).strip()

        if value == "":
            return None

        if valid_options:

            value = value.lower()

            if value not in valid_options:
                print("Invalid option. Try again.")
                continue

        return value


def collect_preferences():

    print("\n==============================")
    print(" SEARCH FOR TOURIST ATTRACTIONS")
    print("==============================")

    print("Leave any question blank to skip it.\n")

    filters = {}

    filters["budget"] = get_optional_input(
        "Preferred budget (low/medium/high): ",
        ["low", "medium", "high"]
    )

    filters["interest_type"] = get_optional_input(
        "Interest type (see/do/eat/drink): ",
        ["see", "do", "eat", "drink"]
    )

    filters["country"] = get_optional_input(
        "Preferred country: "
    )

    filters["city"] = get_optional_input(
        "Preferred city: "
    )

    filters["season"] = get_optional_input(
        "Preferred season (low/medium/high): ",
        ["low", "medium", "high"]
    )

    filters["month"] = get_optional_input(
        "Preferred month (January-December): ",
        [
            "january", "february", "march",
            "april", "may", "june",
            "july", "august", "september",
            "october", "november", "december"
        ]
    )

    return filters


def save_search(user_id, filters):

    prompt = ", ".join(
        f"{key}: {value}"
        for key, value in filters.items()
        if value
    )

    if not prompt:
        prompt = "No filters selected"

    with get_connection() as conn:
        with conn.cursor() as cur:

            # Save search history
            cur.execute(
                """
                INSERT INTO user_prompts
                    (user_id, prompt_date, prompt)
                VALUES
                    (%s, CURRENT_TIMESTAMP, %s)
                """,
                (user_id, prompt)
            )

            # Update saved user preferences
            cur.execute(
                """
                UPDATE user_info
                SET
                    preferred_budget =
                        COALESCE(%s::TEXT, preferred_budget),

                    preferred_season =
                        CASE
                            WHEN %s::TEXT IS NULL
                            THEN preferred_season
                            ELSE ARRAY[%s::TEXT]
                        END

                WHERE user_id = %s
                """,
                (
                    filters["budget"],
                    filters["season"],
                    filters["season"],
                    user_id
                )
            )

    print("\nSearch successfully saved!")


def main():

    user_id = login()

    while True:

        print("\n==============================")
        print("       SEARCH MENU")
        print("==============================")

        print("\n1. Structured search")
        print("2. Natural language search")
        print("3. Log out")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":

            # Structured search
            filters = collect_preferences()

            save_search(user_id, filters)

            results = search_interests(filters, user_id)

        elif choice == "2":

            # Natural language search
            natural_language_search(user_id)

        elif choice == "3":

            print("\nYou have been logged out.")
            break

        else:

            print("\nInvalid choice. Please select 1, 2 or 3.")


if __name__ == "__main__":
    main()