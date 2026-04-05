from langchain.tools import tool

EXCHANGE_RATES = {
    "USD": {"INR": 83.0, "EUR": 0.92},
    "INR": {"USD": 0.012, "EUR": 0.011},
    "EUR": {"USD": 1.08, "INR": 90.0},
}

@tool
def currency_tool(query):
    """
    Convert currency from one unit to another.
    Format: 100 USD to INR
    """
    try:
        amount, from_c, _, to_c = query.upper().split()

        rate = EXCHANGE_RATES[from_c][to_c]
        result = float(amount) * rate

        return f"{amount} {from_c} = {result:.2f} {to_c}"

    except Exception:
        return "Invalid format or unsupported currency"