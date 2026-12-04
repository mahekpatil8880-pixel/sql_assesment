import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

# Global variables
cleaned_df = None
category_report = None
restaurant_report = None

# --------------------------------------------------
# OPTION 1: LOAD AND CLEAN DATA
# --------------------------------------------------

def load_clean_data():

    global cleaned_df

    data = {
        'order_id': list(range(1, 21)),
        'customer_name': [
            'Amit', 'Riya', 'Raj', 'Neha', 'Karan',
            'Priya', 'Aman', 'Sneha', 'Rahul', 'Pooja',
            'Vikas', 'Anjali', 'Rohan', 'Meena', 'Arjun',
            'Simran', 'Kunal', 'Amit', 'Riya', 'Raj'
        ],
        'restaurant_name': [
            'Pizza House', 'Burger Point', 'Spice Garden',
            'Food Corner', 'Pizza House', 'Tasty Bites',
            'Spice Garden', 'Burger Point', 'Food Corner',
            'Pizza House', 'Tasty Bites', 'Spice Garden',
            'Food Corner', 'Burger Point', 'Pizza House',
            'Tasty Bites', 'Spice Garden', 'Pizza House',
            'Burger Point', 'Spice Garden'
        ],
        'category': [
            'Pizza', 'Burger', 'Indian', 'Chinese', 'Pizza',
            'Fast Food', 'Indian', 'Burger', 'Chinese', 'Pizza',
            'Fast Food', 'Indian', 'Chinese', 'Burger', 'Pizza',
            'Fast Food', 'Indian', 'Pizza', 'Burger', 'Indian'
        ],
        'city': [
            'Ahmedabad', 'Surat', 'Ahmedabad', 'Vadodara',
            'Ahmedabad', 'Surat', 'Ahmedabad', 'Surat',
            'Vadodara', 'Ahmedabad', 'Surat', 'Ahmedabad',
            'Vadodara', 'Surat', 'Ahmedabad', 'Surat',
            'Ahmedabad', 'Ahmedabad', 'Surat', 'Ahmedabad'
        ],
        'delivery_time_mins': [
            25, 30, 40, 35, 28, 32, 45, 30, 38, 26,
            42, 33, 36, 29, 31, 44, 27, 25, 30, 40
        ],
        'order_value': [
            250, 300, 450, 400, 350, 200, 500, 280, 400, 270,
            600, 320, 380, 290, 330, 550, 260, 250, 300, 450
        ],
        'rating': [
            4.5, 4.0, 4.2, 3.8, 4.1, 4.3, 4.7, 4.0, 3.9, 4.5,
            4.3, 14.2, 3.7, 4.0, 4.6, 4.4, 4.1, 4.5, 4.0, 4.2
        ]
    }

    df = pd.DataFrame(data)

    # Introduce missing values
    df.loc[3, 'delivery_time_mins'] = np.nan
    df.loc[5, 'order_value'] = np.nan
    df.loc[7, 'rating'] = np.nan
    df.loc[9, 'category'] = np.nan
    df.loc[11, 'customer_name'] = np.nan

    # Introduce three duplicate rows
    df = pd.concat(
        [df, df.iloc[[0, 1, 2]]],
        ignore_index=True
    )

    print("\nBefore Cleaning:")
    print("Shape:", df.shape)
    print("Missing Values:", df.isnull().sum().sum())
    print("Duplicate Rows:", df.duplicated().sum())

    # Fill missing numeric values
    df['delivery_time_mins'] = df['delivery_time_mins'].fillna(
        df['delivery_time_mins'].median()
    )

    df['order_value'] = df['order_value'].fillna(
        df['order_value'].median()
    )

    df['rating'] = df['rating'].fillna(
        round(df['rating'].mean(), 1)
    )

    # Fill missing categorical values
    for col in [
        'customer_name', 'restaurant_name', 'category', 'city'
    ]:
        df[col] = df[col].fillna(df[col].mode()[0])

    # Remove duplicates
    df = df.drop_duplicates().copy()

    # Detect and cap outliers using IQR
    Q1 = df['order_value'].quantile(0.25)
    Q3 = df['order_value'].quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = df[
        (df['order_value'] < lower) |
        (df['order_value'] > upper)
    ]

    print("\nOutlier Rows:")
    print(outliers)

    df['order_value'] = df['order_value'].clip(
        lower=lower, upper=upper
    )

    cleaned_df = df.reset_index(drop=True)

    print("\nAfter Cleaning:")
    print("Shape:", cleaned_df.shape)
    print("Missing Values:", cleaned_df.isnull().sum().sum())
    print("Duplicate Rows:", cleaned_df.duplicated().sum())
    print(cleaned_df)

    return cleaned_df


# --------------------------------------------------
# OPTION 2: RUN SQL ANALYSIS
# --------------------------------------------------

def run_sql_analysis(df):

    global category_report, restaurant_report

    conn = sqlite3.connect('food_delivery.db')

    cursor = conn.cursor()

    # Create tables
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS restaurants")

    cursor.execute("""
        CREATE TABLE restaurants (
            restaurant_id INTEGER PRIMARY KEY,
            name TEXT,
            category TEXT,
            city TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            restaurant_id INTEGER,
            order_value REAL,
            delivery_time_mins REAL,
            rating REAL
        )
    """)

    # Insert unique restaurants
    restaurants = df[
        ['restaurant_name', 'category', 'city']
    ].drop_duplicates().reset_index(drop=True)

    restaurants['restaurant_id'] = range(1, len(restaurants) + 1)

    cursor.executemany("""
        INSERT INTO restaurants
        (restaurant_id, name, category, city)
        VALUES (?, ?, ?, ?)
    """, [
        (int(row.restaurant_id), row.restaurant_name,
         row.category, row.city)
        for row in restaurants.itertuples(index=False)
    ])

    # Map restaurant names to IDs
    restaurant_map = dict(zip(
        restaurants['restaurant_name'],
        restaurants['restaurant_id']
    ))

    # Insert orders
    for row in df.itertuples(index=False):
        cursor.execute("""
            INSERT INTO orders
            VALUES (?, ?, ?, ?, ?)
        """, (
            int(row.order_id),
            int(restaurant_map[row.restaurant_name]),
            float(row.order_value),
            float(row.delivery_time_mins),
            float(row.rating)
        ))

    conn.commit()

    # Query 1: GROUP BY with aggregate functions
    query1 = """
        SELECT
            r.category,
            COUNT(o.order_id) AS total_orders,
            SUM(o.order_value) AS total_revenue,
            ROUND(AVG(o.rating), 2) AS avg_rating
        FROM restaurants r
        JOIN orders o
            ON r.restaurant_id = o.restaurant_id
        GROUP BY r.category
        ORDER BY total_revenue DESC
    """

    category_report = pd.read_sql_query(query1, conn)

    print("\nCategory-wise SQL Analysis:")
    print(category_report.to_string(index=False))

    # Query 2: JOIN restaurants and orders
    query2 = """
        SELECT
            r.name AS restaurant_name,
            r.city,
            o.order_id,
            o.order_value,
            o.delivery_time_mins,
            o.rating
        FROM restaurants r
        JOIN orders o
            ON r.restaurant_id = o.restaurant_id
        ORDER BY r.name
    """

    restaurant_report = pd.read_sql_query(query2, conn)

    print("\nRestaurant and Order Details:")
    print(restaurant_report.to_string(index=False))

    conn.close()

    print("\nSQL analysis completed.")

    return category_report, restaurant_report


# --------------------------------------------------
# OPTION 3: VIEW CHARTS
# --------------------------------------------------

def view_charts(df):

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Chart 1: Orders by category
    sns.countplot(
        data=df,
        x='category',
        ax=axes[0]
    )

    axes[0].set_title('Orders by Category')
    axes[0].set_xlabel('Restaurant Category')
    axes[0].set_ylabel('Number of Orders')
    axes[0].tick_params(axis='x', rotation=30)

    # Chart 2: Average delivery time by city
    sns.barplot(
        data=df,
        x='city',
        y='delivery_time_mins',
        errorbar=None,
        ax=axes[1]
    )

    axes[1].set_title('Average Delivery Time by City')
    axes[1].set_xlabel('City')
    axes[1].set_ylabel('Average Delivery Time (minutes)')

    plt.tight_layout()
    plt.show()


# --------------------------------------------------
# OPTION 4: EXPORT REPORT TO EXCEL
# --------------------------------------------------

def export_report(df):

    global category_report, restaurant_report

    # Run SQL analysis if it has not been run yet
    if category_report is None or restaurant_report is None:
        run_sql_analysis(df)

    file_name = 'food_delivery_report.xlsx'

    with pd.ExcelWriter(file_name) as writer:

        df.to_excel(
            writer,
            sheet_name='Cleaned_Data',
            index=False
        )

        category_report.to_excel(
            writer,
            sheet_name='Category_Analysis',
            index=False
        )

        restaurant_report.to_excel(
            writer,
            sheet_name='Restaurant_Analysis',
            index=False
        )

    print("\nExcel report exported successfully!")
    print("File:", file_name)


# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

while True:

    print("\n===== FOOD DELIVERY ANALYTICS =====")
    print("1. Load & Clean Data")
    print("2. Run SQL Analysis")
    print("3. View Charts")
    print("4. Export Report")
    print("0. Exit")

    choice = input("Enter your choice: ")

    if choice == '1':
        cleaned_df = load_clean_data()

    elif choice == '2':
        if cleaned_df is None:
            print("Please select Option 1 first.")
        else:
            run_sql_analysis(cleaned_df)

    elif choice == '3':
        if cleaned_df is None:
            print("Please select Option 1 first.")
        else:
            view_charts(cleaned_df)

    elif choice == '4':
        if cleaned_df is None:
            print("Please select Option 1 first.")
        else:
            export_report(cleaned_df)

    elif choice == '0':
        print("Thank you for using Food Delivery Analytics!")
        break

    else:
        print("Invalid choice. Please try again.")
