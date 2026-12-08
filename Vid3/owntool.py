from langchain.tools import tool

@tool
def get_greetings(name: str) -> str:
    """Returns a greeting message for the given name."""
    return f"Hello, {name}! Welcome to our AI world."


result = get_greetings.invoke({"name": "Alice"})

print(get_greetings.name)  # Output: get_greetings
print(get_greetings.description)  # Output: Returns a greeting message for the given name.
print(get_greetings.args)  # Output: {'name': <class 'str'>}