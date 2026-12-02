"""Example study script bundled as harmless sample data."""


def average(values):
    return sum(values) / len(values) if values else 0


if __name__ == "__main__":
    print(average([4, 6, 8]))
