def normalize(x):
    lo = x.min()
    return (x - lo) / (x.max() - lo)
