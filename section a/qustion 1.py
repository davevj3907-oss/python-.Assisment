#Answer 1

cart = [
    ("Pizza", 200),
    ("Burger", 100),
    ("Pasta", 180),
    ("Dosa", 120),
    ("Biryani", 250)
]

count = 0
subtotal = 0

for name, price in cart:
    if price > 150:
        print(name, price)
        count += 1
        subtotal += price

print("Total Items:", count)
print("Subtotal:", subtotal)
"""Comparison:
A direct for loop is more memory-efficient because it processes the original list without creating an extra copy.
Slicing creates a new list and requires additional memory. For 200 items, a direct for loop uses O(1) extra space, while slicing requires O(n) extra space.
Therefore, using a direct for loop is the better approach."""
