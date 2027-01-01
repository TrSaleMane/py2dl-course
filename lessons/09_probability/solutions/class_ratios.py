def class_ratios(labels, k):
    ratios = []
    for c in range(k):
        ratios.append((labels == c).sum() / len(labels))
    return np.array(ratios)
