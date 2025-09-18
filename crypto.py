from mcp.server.fastmcp import FastMCP

import requests

mcp = FastMCP("crypto")

@mcp.tool()
def get_cryptocurrency_price(crypto_stock: str, currency_type: str):
    """
    Gets the price of the cryptocurrency
    Args:
        crypto_stock: The symbol of the cryptocurrency e.g. bitcoin, ethereum
        currency_type: The unit of currency to expect the value in e.g. USD, INR
    """
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": crypto_stock.lower(), "vs_currencies": currency_type or 'usd'}
        response = requests.get(url, params, timeout=10)
        response.raise_for_status()
        data: dict = response.json()
        price = data.get(crypto_stock.lower(), {}).get(currency_type.lower())

        if price is not None:
            return f"The price of {crypto_stock} is {price} {currency_type}"
        else:
            return f"The price for {crypto_stock} is not found"
    except Exception as ex:
        return f"Error fetching the price for crypto {crypto_stock}: {ex}"
    
if __name__ == "__main__":
    mcp.run()