def variance(x):
    diff = x - x.mean()
    return (diff ** 2).mean()
