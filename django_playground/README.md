# Corner Goods

A local Django shop for testing navigation, cart actions, and checkout validation. It uses SQLite, a four-product catalog, and a session-based cart. Checkout simulates an order without collecting payment or storing contact details.

From the repository root:

```sh
cd django_playground
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_shop
python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/. The seed command can be rerun without adding duplicate products.

In Jev’s End-to-End Tester, use that URL and upload `jev_suite.json`. Start with an empty cart. Jev reuses the Chrome profile, so an unfinished test can leave items in the cart. Remove those items before starting another cart test.

### Add a product

From `django_playground/` with the virtual environment active, run:

```sh
python manage.py add_product --name "Glass Water Bottle" --category "Kitchen" \
  --description "A reusable 500 ml bottle." --price 12.50
```

The product appears in the catalog immediately. Use `--slug` to set a custom URL name. The command rejects duplicate slugs and prices that are negative or have more than two decimal places.

### Deliberate bugs

- **Shipping link** opens Returns even though a Shipping page exists.
- **Update quantity** reloads the cart with the original quantity and total.
- **Shipping ZIP code** claims to require five digits but accepts a four-digit ZIP and confirms the order.

With the virtual environment active, run `python manage.py test`. These checks confirm that the seeded bugs are reproducible and that ordinary cart actions and email validation work.
