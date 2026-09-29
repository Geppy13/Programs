# Examples of common control structures in Python.
# Run this file to see each example execute in sequence.
#
# BAI-1150 - Python Programming for Beginners using AI
# Week 4: Python Control Structures
# September 18th, 2026
#

def demonstrate_if(age):
	"""An if statement runs its block only when a condition is true."""
	# The indented block runs only when the condition is true.
	print("\n1. if statement")
	if age >= 18:
		print(f"   {age} is at least 18.")


def demonstrate_if_else(number):
	"""An if/else statement chooses between two paths."""
	# Exactly one of these two branches will run.
	print("\n2. if/else statement")
	if number % 2 == 0:
		print(f"   {number} is even.")
	else:
		print(f"   {number} is odd.")


def demonstrate_if_elif_else(score):
	"""An if/elif/else chain chooses the first matching condition."""
	# Python checks each condition from top to bottom and stops at the first match.
	print("\n3. if/elif/else statement")
	if score >= 90:
		letter = "A"
	elif score >= 80:
		letter = "B"
	elif score >= 70:
		letter = "C"
	else:
		letter = "Needs more practice"
	print(f"   A score of {score} earns: {letter}")


def demonstrate_while():
	"""A while loop repeats while its condition remains true."""
	# The loop condition is checked before each repetition.
	print("\n4. while loop")
	count = 1
	while count <= 3:
		print(f"   Count is {count}")
		count += 1


def demonstrate_do_while():
	"""Python has no native do-while; while True runs once before checking."""
	# This body runs first, then break ends the loop when the condition is met.
	print("\n5. do-while pattern")
	count = 1
	while True:
		print(f"   Count is {count}")
		count += 1
		if count > 3:
			break


def demonstrate_switch(choice):
	"""Python 3.10+ uses match/case for switch-style selection."""
	# match compares the value with each case and uses the first match.
	print("\n6. switch-style statement (match/case)")
	match choice:
		case 1:
			message = "You selected the first option."
		case 2:
			message = "You selected the second option."
		case 3:
			message = "You selected the third option."
		case _:
			message = "That option is not available."
	print(f"   {message}")


def demonstrate_comparison(first_number, second_number):
	"""Comparison operators test the relationship between two values."""
	# Comparison expressions evaluate to either True or False.
	print("\n7. comparison operators")
	if first_number > second_number:
		print(f"   {first_number} is greater than {second_number}.")
	elif first_number < second_number:
		print(f"   {first_number} is less than {second_number}.")
	else:
		print("   The two numbers are equal.")


def demonstrate_nested_if(has_ticket, is_old_enough):
	"""Nested if statements place one decision inside another decision."""
	# The second condition is checked only when the first condition is true.
	print("\n8. nested if statement")
	if has_ticket:
		if is_old_enough:
			print("   You may enter the event.")
		else:
			print("   You have a ticket, but you are not old enough.")
	else:
		print("   You need a ticket to enter.")


def demonstrate_for_loop():
	"""A for loop visits each item in a sequence."""
	# The loop body runs once for every item in the list.
	print("\n9. for loop")
	fruits = ["apple", "banana", "cherry"]
	for fruit in fruits:
		print(f"   Fruit: {fruit}")


def demonstrate_break_and_continue():
	"""break exits a loop; continue skips to the next repetition."""
	print("\n10. break and continue")
	for number in range(1, 8):
		if number == 3:
			# Skip 3 and continue with the next loop iteration.
			continue
		if number == 6:
			# Stop the loop completely when number reaches 6.
			break
		print(f"   Processed number: {number}")


def demonstrate_menu_loop():
	"""A loop can process a series of menu choices until an exit choice."""
	# A real program could replace this list with input from a user.
	print("\n11. menu loop")
	choices = ["help", "status", "exit"]
	for choice in choices:
		if choice == "exit":
			print("   Exiting the menu.")
			break
		if choice == "help":
			print("   Help: choose status or exit.")
			continue
		print(f"   Current selection: {choice}")


def main():
	# Call each example with a value so students can observe its behavior.
	demonstrate_if(age=20)
	demonstrate_if_else(number=7)
	demonstrate_if_elif_else(score=85)
	demonstrate_while()
	demonstrate_do_while()
	demonstrate_switch(choice=2)
	demonstrate_comparison(first_number=12, second_number=8)
	demonstrate_nested_if(has_ticket=True, is_old_enough=False)
	demonstrate_for_loop()
	demonstrate_break_and_continue()
	demonstrate_menu_loop()


if __name__ == "__main__":
	main()
