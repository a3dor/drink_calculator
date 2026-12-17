import re
import Drink
import json
from pathlib import Path

drinks_file = Path(__file__).parent / "drinks.json"

decimal_round_two_regex = re.compile(r"""
    ^                   # start
    (?:                 # integer or decimal
        \d+             # whole number
        (?:\.\d{1,2})?  # optional decimal with 1–2 digits
      |                 # OR
        \.\d{1,2}       # numbers like .5 or .25
    )
    $                   # end
""", re.VERBOSE)

def get_positive_int(prompt: str) -> int:
    """
    Asks for user input until the user enters a positive integer.

    Args:
        prompt (str): Message to ask the user.

    Returns:
        int: The positive integer provided by the user.
    """
    while True:
        user_input = input(f"{prompt}\n")

        if user_input.isdecimal():
            if int(user_input) > 0:
                return int(user_input)
            else :
                print("Invalid number.")
        else:
            print("Invalid number.")

def get_positive_float(prompt: str) -> float:
    """
    Asks for user input until the user enters a positive float with maximum 2 decimal places.

    Args:
        prompt (str): Message to ask the user.

    Returns:
        float: The positive float provided by the user.
    """
    while True:
        user_input = input(f"{prompt}\n")

        if bool(decimal_round_two_regex.match(user_input)):
            if float(user_input) > 0:
                return float(user_input)
            else :
                print("Invalid number.")
        else:
            print("Invalid number.")

def get_percentage(prompt: str) -> float:
    """
    Asks for user input until the user enters a percentage in decimals (with four decimal places).

    Args:
        prompt (str): Message to ask the user.

    Returns:
        float: The positive float provided by the user.
    """
    while True:
        user_input = input(f"{prompt}\n")

        if bool(decimal_round_two_regex.match(user_input)):
            if (float(user_input) >= 0) & (float(user_input) <= 1):
                return float(user_input)
            else:
                print("Invalid share.")
        else:
            print("Invalid share.")

def save_drink(drink_name: str, existing_drinks: list[dict]) -> Drink.Drink:
    """
    Saves a drink to the drinks.json file given its name and asks for ingredients.

    Args:
        drink_name (str): The name of the drink.
        existing_drinks (list[dict]): All drinks in the drinks.json file.

    Returns:
        Drink.Drink: The saved drink.
    """
    new_drink = Drink.Drink(drink_name)
    while True:
        ingredient_name = input("Enter an ingredient:\n").upper()
        ingredient_amount = get_positive_int("Enter an amount for said ingredient in ml:")
        new_drink.add_ingredient(ingredient_amount, ingredient_name)
        another = input("Would you like to add another ingredient? [Y]\n")
        if another == "Y" or another == "y":
            continue
        else:
            break
    existing_drinks.append(new_drink.to_dict())
    with open(drinks_file, "w", encoding="utf-8") as f:
        json.dump(existing_drinks, f, indent=2, ensure_ascii=True)
    return new_drink

def merge_ingredient_lists(list1, list2):
    for ingredient in list2:
        add = True
        for idx, i in enumerate(list1):
            if i[1] == ingredient[1]:
                added_amount = i[0] + ingredient[0]
                list1[idx] = (added_amount, i[1])
                add = False
                break
            else:
                continue
        if add:
            list1.append(ingredient)

def collect_ingredients(drinks: list[Drink.Drink]) -> list[tuple[int, str]]:
    """
    Creates a list of ingredients and their amounts per portion from the given list of drinks.

    Args:
        drinks (list[Drink.Drink]): The given list of drinks.

    Returns:
        list[tuple[int,str]]: The list of ingredients and their amounts per portion.
    """
    all_ingredients = []
    for drink in drinks:
        merge_ingredient_lists(all_ingredients, drink.ingredients)
    return all_ingredients

def scale_ingredients(ingredients: list[tuple[int, str]], factor: float) -> list[tuple[float, str]]:
    return [(amount * factor, name) for amount, name in ingredients]

def format_result_as_string(result: list[tuple[float, str]]) -> str:
    """
    Formats the given result as a string.

    Args:
        result (list[tuple[float, str]]): List of ingredients and their total needed amounts.

    Returns:
        str: Formatted string showing each ingredient and its needed amount sorted by their amount.
    """
    result.sort(key=lambda item: item[0])
    lines = ["-- Needed Ingredients --"]
    for amount, name in result:
        amount_in_litres = amount / 1000
        if isinstance(amount_in_litres, float):
            amount_str = f"{amount_in_litres:.2f}"
        else:
            amount_str = str(amount_in_litres)
        lines.append(f"> {name}: {amount_str}L")
    return "\n".join(lines)