
import random
import math

def calculate_frequency(numbers):
    """Calculate the frequency of leading digits 1 through 9 in a list of two-digit numbers.

    Args:
        numbers (list): List of two-digit integers.

    Returns:
        dict: Dictionary with leading digits 1-9 as keys and counts as values.
    """
    frequency = {i: 0 for i in range(1, 10)}
    for number in numbers:
        leading_digit = int(str(number)[0])
        frequency[leading_digit] += 1
    return frequency


def frequency_to_percentage(frequency):
    """Convert frequency counts into percentages of the total distribution.

    Args:
        frequency (dict): Dictionary of digit frequencies.

    Returns:
        dict: Dictionary of digit percentages.
    """
    total = sum(frequency.values())
    return {digit: (count / total) * 100 for digit, count in frequency.items()}


def benford_distribution():
    """Calculate and print the expected Benford distribution for digits 1-9.

    Returns:
        dict: Dictionary of Benford percentages.
    """
    distribution = {
        digit: math.log10(1 + 1 / digit) * 100
        for digit in range(1, 10)
    }

    print("Benford Distribution")
    print("--------------------")
    for digit, percent in distribution.items():
        print(f"{digit}: {percent:.4f}%")
    print()

    return distribution


# ---------------- Main Script ---------------- #

# Create a random list of 1,500 two-digit numbers
random_numbers = [random.randint(10, 99) for _ in range(1500)]

print("Random list created with", len(random_numbers), "two-digit numbers.\n")

# Function 1: Frequency
frequency = calculate_frequency(random_numbers)
print("Frequency of Leading Digits")
print("---------------------------")
for digit, count in frequency.items():
    print(f"{digit}: {count}")
print()

# Function 2: Percentages
actual_percentages = frequency_to_percentage(frequency)
print("Actual Distribution (%)")
print("-----------------------")
for digit, percent in actual_percentages.items():
    print(f"{digit}: {percent:.4f}%")
print()

# Function 3: Benford Distribution
benford = benford_distribution()

# Side-by-side comparison
print("Digit | Benford (%) | Actual (%)")
print("--------------------------------")
for digit in range(1, 10):
    print(f"{digit:>5} | {benford[digit]:>11.4f} | {actual_percentages[digit]:>10.4f}")
