### Task 2: Restaurant Menu Organiser

import random

menu = {
    "Pizza": {"price": 250, "category": "Main"},
    "Burger": {"price": 150, "category": "Main"},
    "French Fries": {"price": 100, "category": "Starter"},
    "Soup": {"price": 120, "category": "Starter"},
    "Ice Cream": {"price": 80, "category": "Dessert"},
    "Brownie": {"price": 130, "category": "Dessert"}
}

budget = int(input("Enter your budget: "))

# Show items according to budget
budget_picks = [
    item for item, details in menu.items()
    if details["price"] < budget
]

print("\nBudget Picks:")
for item in budget_picks:
    print(item, "- Rs.", menu[item]["price"])

# Select a random item
chef_pick = random.choice(list(menu.keys()))

print("\nChef's Pick of the Day:", chef_pick)

# Group menu items by category
categories = {}

for item, details in menu.items():
    category = details["category"]

    if category not in categories:
        categories[category] = []

    categories[category].append((item, details["price"]))

# Display category-wise items and average price
print("\nRestaurant Menu:")

for category, items in categories.items():
    total = 0

    print("\n", category)

    for item, price in items:
        print(item, "- Rs.", price)
        total += price

    average = total / len(items)
    print("Average Price: Rs.", round(average, 2))
