def normal_samples(mean, std, n, seed):
    rng = np.random.default_rng(seed)
    return rng.normal(mean, std, size=n)
