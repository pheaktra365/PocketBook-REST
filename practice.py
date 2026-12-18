# All numbers are cents. Try adding another expense.
income = 10000
expenses = [250, 1000]
budget = 2000

spent = sum(expenses)
print(f"Monthly net = ${(income - spent) / 100:.2f}")
print(f"Budget left = ${(budget - spent) / 100:.2f}")
