#1

"""write a simple Python program using SQLite, Pandas, and Matplotlib. Connect to a food delivery
database named food_delivery.db containing an orders table with columns order_id, restaurant_name,
category, order_value, rating, and delivery_time_mins. Find the top 3 restaurants by average
customer rating, considering only restaurants with at least 5 orders. Calculate each restaurant's
revenue share as a percentage of the total revenue of these top 3 restaurants. Plot a horizontal
bar chart of average ratings and show revenue share percentages on the bars. Handle a missing
database file and an empty query result with clear error messages."""

#2
#AI code

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect("food_delivery.db")

query = """
SELECT restaurant_name,
       AVG(rating) AS avg_rating,
       SUM(order_value) AS revenue
FROM orders
HAVING COUNT(*) >= 5
GROUP BY restaurant_name
ORDER BY avg_rating DESC
LIMIT 3
"""

df = pd.read_sql_query(query, conn)
print(df)

conn.close()



#corrected code

import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Check whether database exists
if not os.path.exists("food_delivery.db"):
    print("Error: food_delivery.db file not found.")

else:
    try:
        conn = sqlite3.connect("food_delivery.db")

        query = """
        SELECT restaurant_name,
               ROUND(AVG(rating), 2) AS avg_rating,
               SUM(order_value) AS revenue,
               COUNT(*) AS total_orders
        FROM orders
        GROUP BY restaurant_name
        HAVING COUNT(*) >= 5
        ORDER BY avg_rating DESC
        LIMIT 3
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        # Check whether query returned rows
        if df.empty:
            print("No restaurants found with at least 5 orders.")

        else:
            # Calculate revenue share percentage
            total_revenue = df["revenue"].sum()

            if total_revenue == 0:
                df["revenue_share"] = 0.0
            else:
                df["revenue_share"] = (
                    df["revenue"] / total_revenue * 100
                )

            print("Top 3 Restaurants:")
            print(df)

            # Plot horizontal bar chart
            plt.figure(figsize=(9, 5))

            bars = plt.barh(
                df["restaurant_name"],
                df["avg_rating"]
            )

            # Display revenue share on each bar
            for bar, share in zip(bars, df["revenue_share"]):
                plt.text(
                    bar.get_width(),
                    bar.get_y() + bar.get_height() / 2,
                    f"  {share:.1f}%",
                    va="center"
                )

            plt.title("Top 3 Restaurants by Average Rating")
            plt.xlabel("Average Customer Rating")
            plt.ylabel("Restaurant Name")
            plt.tight_layout()
            plt.show()

    except sqlite3.Error as e:
        print("Database error:", e)
