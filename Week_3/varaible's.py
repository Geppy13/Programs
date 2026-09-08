# Basic Python variables and their usage

# Integer
age = 25
print("Age:", age)
print("Next year:", age + 1)

# Float
height = 5.9
print("Height:", height)

# String
name = "Alex"
print("Name:", name)
print("Greeting:", "Hello, " + name)

# Boolean
is_student = True
print("Is student:", is_student)

# None
middle_name = None
print("Middle name:", middle_name)

# List: ordered, changeable collection
colors = ["red", "green", "blue"]
print("Colors:", colors)
colors.append("yellow")
print("First color:", colors[0])

# Tuple: ordered, unchangeable collection
coordinates = (10, 20)
print("Coordinates:", coordinates)

# Set: unordered collection of unique values
numbers = {1, 2, 3, 3}
print("Unique numbers:", numbers)

# Dictionary: key-value pairs
student = {
    "name": "Alex",
    "age": 25,
    "major": "Computer Science"
}
print("Student name:", student["name"])
student["age"] = 26
print("Updated student:", student)

# Basic calculations
x = 10
y = 3

print("Addition:", x + y)
print("Subtraction:", x - y)
print("Multiplication:", x * y)
print("Division:", x / y)
print("Whole-number division:", x // y)
print("Remainder:", x % y)
print("Power:", x ** y)

# Checking a variable's type
print(type(age))
print(type(height))
print(type(name))
print(type(colors))