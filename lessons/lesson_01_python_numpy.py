import numpy as np

# --- Core Python ---
sales = [1200, 3400, 2800, 5100, 4300]
print("Total:", sum(sales), "| Average:", sum(sales) / len(sales))

shop = {"name": "Skylux", "city": "Nairobi", "staff": 12}
print(shop["name"], "is in", shop["city"])

def vat(amount, rate=0.16):
    return round(amount * rate, 2)

print("VAT per sale:", [vat(s) for s in sales])
print("Big sales:", [s for s in sales if s > 3000])

# --- NumPy: fast math on whole arrays ---
arr = np.array(sales)
print("Mean:", arr.mean(), "| Std:", arr.std().round(2), "| Max at index:", arr.argmax())
print("Filter > 3000:", arr[arr > 3000])
print("With VAT:", arr * 1.16)

m = np.arange(12).reshape(3, 4)
print(m)
print("Column sums:", m.sum(axis=0), "| Row sums:", m.sum(axis=1))

# EXERCISE: write a function that returns the % change between two numbers,
# then apply it to consecutive values in `sales`.
