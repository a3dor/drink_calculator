import Drink
import json
import Lib

def add_drink() -> Drink.Drink:
    """
    Asks for a drink to add.
    Scans the drinks.json file for said drink and adds it to the drinks.json file if it doesn't already exist.

    Returns:
        Drink.Drink: The added drink.
    """
    drink_name = input("Enter a drink to add:\n").upper()
    if not Lib.drinks_file.exists():
        return Lib.save_drink(drink_name, [])
    else:
        with open("drinks.json", "r") as f:
            drinks = json.load(f)
            for d in drinks:
                if d["name"] == drink_name:
                    return Drink.Drink.from_dict(d)
                else:
                    continue
            return Lib.save_drink(drink_name, drinks)

def calc(drinks: list[Drink.Drink], distributed_drinks: float) -> list[tuple[float, str]]:
    """
    Calculates the needed amount of each ingredient based on the drinks and the amount of all drinks consumed.

    Args:
        drinks (list[Drink.Drink]): The list of drinks.
        distributed_drinks (float): The amount of portions consumed for each drink.

    Returns:
        list[(int,str)]: Each ingredient and the total needed amount.
    """
    if drinks:
        return Lib.scale_ingredients(Lib.collect_ingredients(drinks), distributed_drinks)
    else:
        return []

def run() -> list[tuple[float, str]]:
    """
    Runs the easy drink calculator.

    Returns:
        str: The result of the calculation as a formatted string.
    """
    print("-- EASY DRINK CALCULATOR --\n")
    number_of_participants = Lib.get_positive_int("Enter the number of participants:")
    duration = Lib.get_positive_float("Enter the event duration in HOURS:")
    drinking_frequency = Lib.get_positive_float("Enter average drinks per hour:")
    total_drinks = number_of_participants * duration * drinking_frequency
    drinks = [add_drink()]
    while True:
        user_input = input(f"Add another drink? [Y]\n")
        if user_input == "Y" or user_input == "y":
            drinks.append(add_drink())
        else:
            break
    distributed_drinks = total_drinks / len(drinks)
    result = calc(drinks, distributed_drinks)
    return result
