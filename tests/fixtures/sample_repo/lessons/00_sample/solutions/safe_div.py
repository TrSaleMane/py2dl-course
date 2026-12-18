def safe_div(a, b):
    if b == 0:
        raise ValueError("0 で割れない")
    return a / b
