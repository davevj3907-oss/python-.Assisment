### Task 3: Delivery Agent Manager with File Logging

# Custom exception
class MaxOrdersExceeded(Exception):
    pass


# Parent class
class DeliveryAgent:
    def __init__(self, name, phone):
        self.name = name
        self.phone = phone
        self.orders = []

    def assign_order(self, order_id):
        if len(self.orders) >= 5:
            raise MaxOrdersExceeded("Agent already has 5 active orders!")

        self.orders.append(order_id)
        print("Order assigned successfully.")

        
# Child class
class SeniorAgent(DeliveryAgent):
    def __init__(self, name, phone, performance_score):
        super().__init__(name, phone)
        self.performance_score = float(performance_score)

    # Method overriding
    def assign_order(self, order_id):
        print("Agent Performance Score:", self.performance_score)
        super().assign_order(order_id)


# Create delivery agent
agent = SeniorAgent("Vraj", "9876543210", 9.5)

# Assign orders
while True:
    order_id = input("\nEnter order ID or type done: ")

    if order_id.lower() == "done":
        break

    try:
        agent.assign_order(order_id)
        message = f"{agent.name} assigned order {order_id}\n"

    except MaxOrdersExceeded as e:
        print(e)
        message = f"Error: {e}\n"

    finally:
        file = None

        try:
            file = open("agents_log.txt", "a")
            file.write(message)
        except OSError as e:
            print("File error:", e)
        finally:
            if file is not None:
                file.close()

print("\nAgent Name:", agent.name)
print("Phone:", agent.phone)
print("Total Orders:", len(agent.orders))
print("Assigned Orders:", agent.orders)


