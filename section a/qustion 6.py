#Answer 6:

'''Django ORM Query:

We can use filter(), order_by() and Django's `Paginator` class to display restaurant orders.

python
from django.core.paginator import Paginator
from .models import Order'''

orders = Order.objects.filter(
    restaurant=request.user.restaurant,
    status__in=['Preparing', 'Out for delivery']
).order_by('-created_at')

paginator = Paginator(orders, 20)

page_number = request.GET.get('page')
page_obj = paginator.get_page(page_number)


'''Explanation:

-filter() displays only the selected restaurant's orders with the required status.
- order_by() sorts orders by placement time.
- Paginator displays 20 orders per page.

Risks of Raw SQL:

1. Security Risk: Raw SQL can cause SQL injection if user input is directly added to the query. Django ORM helps prevent this by safely handling query parameters.

2. Maintenance Risk: Raw SQL is harder to manage and may need changes when database tables or structures change. Django ORM makes database operations easier to maintain.

Therefore, Django ORM is useful for writing secure and maintainable database queries.'''