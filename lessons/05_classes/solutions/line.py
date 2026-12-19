class Line:
    def __init__(self, a, b):
        self.a = a
        self.b = b

    def predict(self, x):
        return self.a * x + self.b

    def predict_all(self, xs):
        result = []
        for x in xs:
            result.append(self.predict(x))
        return result
