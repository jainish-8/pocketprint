
def count_transaction(transactions):
    return len(transactions)


def get_total_by_type(transactions, transaction_type):
    total = 0

    for transaction in transactions:
        if transaction["type"] == transaction_type:
            total += transaction["amount"]

    return total


def get_latest_transaction(transactions):
    if len(transactions) == 0:
        return None

    return transactions[-1]
