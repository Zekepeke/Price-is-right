def filter_outliers_iqr(prices: list[float]) -> list[float]:
    """
    Remove outliers using the IQR method.
    Returns cleaned list with outliers removed.
    Falls back to original list if too few data points.
    """
    if len(prices) < 4:
        return prices

    sorted_prices = sorted(prices)
    n = len(sorted_prices)

    q1 = sorted_prices[n // 4]
    q3 = sorted_prices[(3 * n) // 4]
    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    filtered = [p for p in sorted_prices if lower_bound <= p <= upper_bound]
    return filtered if len(filtered) >= 3 else sorted_prices
