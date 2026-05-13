from database import product

all_products = list(product.find({}))
print(f"Total products: {len(all_products)}")
for p in all_products:
    print(f"Name: {p.get('name')}, Category: {p.get('category')}, ID: {p.get('id')}, _ID: {p.get('_id')}")
