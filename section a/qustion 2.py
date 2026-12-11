#Answer 2:

#We can use nested dictionary and list comprehension to create a flat list of all dishes sold by restaurants in Mumbai.
weekly_sales = {
    "Restaurant A": {"Pizza": 50, "Burger": 30},
    "Restaurant B": {"Pasta": 40, "Dosa": 25},
    "Restaurant C": {"Biryani": 60}
}
mumbai_restaurants = ["Restaurant A", "Restaurant C"]

dishes = [
    dish
    for restaurant, items in weekly_sales.items()
    if restaurant in mumbai_restaurants
    for dish in items
]

print(dishes)
