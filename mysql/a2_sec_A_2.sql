#SCENARIO-4

create database restaurants;
use restaurants;

CREATE TABLE restaurants (
    restaurant_id INT PRIMARY KEY,
    name varchar(30),
    city varchar(15),
    category varchar(30)
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    restaurant_id INT,
    order_value int,
    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(restaurant_id)
);

INSERT INTO restaurants
    (restaurant_id, name, city, category)
VALUES
    (1, 'Pizza House', 'Ahmedabad', 'Pizza'),
    (2, 'Burger Point', 'Surat', 'Burger'),
    (3, 'Spice Garden', 'Ahmedabad', 'Indian'),
    (4, 'Food Corner', 'Vadodara', 'Chinese'),
    (5, 'Tasty Bites', 'Surat', 'Fast Food');
    
INSERT INTO orders
    (order_id, customer_id, restaurant_id, order_value)
VALUES
    (101, 201, 1, 500),
    (102, 202, 2, 300),
    (103, 203, 1, 700),
    (104, 204, 3, 450),
    (105, 205, 2, 250),
    (106, 206, 3, 600);

select 
	r.name,
    sum(o.order_value) as total_revenue
from restaurants as r
left join orders as o
on r.restaurant_id = o.restaurant_id
group by r.name;


#SCENARIO-5

drop table deliveries;
CREATE TABLE deliveries (
    agent_id INT,
    agent_name varchar(20),
    city varchar(20),
    completed_deliveries INT
);

INSERT INTO deliveries VALUES
(1, 'Amit', 'Ahmedabad', 50),
(2, 'Ravi', 'Ahmedabad', 40),
(3, 'Neha', 'Ahmedabad', 30),
(4, 'Priya', 'Surat', 45),
(5, 'Raj', 'Surat', 35);

SELECT
    agent_name,
    city,
    completed_deliveries,
    RANK() OVER (PARTITION BY city ORDER BY completed_deliveries DESC) AS agent_rank,
    LAG(completed_deliveries) OVER (PARTITION BY city ORDER BY completed_deliveries DESC) AS previous_deliveries
FROM deliveries;

