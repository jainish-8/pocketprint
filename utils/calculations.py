def calculate_balance(expenses, income):
    return income - expenses

def calculate_savings_percentage(expenses, income):
    if income == 0:
        return 0
    savings = income - expenses
    return (savings / income) * 100