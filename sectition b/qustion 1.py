### Task 1: Order Cart Calculator


menu = [
    ("Pizza", 250),
    ("Burger", 120),
    ("Sandwich", 100),
    ("Pasta", 180),
    ("French Fries", 80),
    ("Cold Coffee", 90)
]

cart = []

def calculate_total(cart):
    total = 0
    for item in cart:
        total = total + item[1]
    return total

print("Welcome to DineQuick")
print("----- Menu -----")

for i in range(len(menu)):
    print(i + 1, menu[i][0], "- Rs.", menu[i][1])

while True:
    choice = input("Enter item number or type done: ")

    if choice.lower() == "done":
        break

    if choice.isdigit() and 1 <= int(choice) <= len(menu):
        cart.append(menu[int(choice) - 1])
        print("Item added to cart.")
    else:
        print("Please enter a valid item number.")

base_total = calculate_total(cart)

if base_total > 600:
    gst_rate = 18
elif base_total > 300:
    gst_rate = 5
else:
    gst_rate = 0

gst_amount = base_total * gst_rate / 100
final_amount = base_total + gst_amount

print("\n----- Order Summary -----")

for item in cart:
    print(item[0], "- Rs.", item[1])

print("Base Total: Rs.", base_total)
print("GST Rate:", gst_rate, "%")
print("GST Amount: Rs.", round(gst_amount, 2))
print("Final Payable Amount: Rs.", round(final_amount, 2))

print("Thank you for ordering!")
