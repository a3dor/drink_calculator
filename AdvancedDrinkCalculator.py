import Drink
import json
import Lib
from enum import Enum

class Frequency(Enum):
    HIGH = 1.5
    MEDIUM = 1.0
    LOW = 0.5

def get_frequency() -> Frequency:
    while True:
        frequency_input = input("Enter the frequency of the drink: [H|M|L]\n").upper()
        match frequency_input:
            case "HIGH" | "H":
                return Frequency.HIGH
            case "MEDIUM" | "M":
                return Frequency.MEDIUM
            case "LOW" | "L":
                return Frequency.LOW
            case _:
                print("Invalid frequency.")
                continue
    return Frequency.MEDIUM

def add_drink(added_drinks: list[tuple[Drink.Drink, Frequency]]) -> tuple[Drink.Drink, Frequency]:
    """
    Asks for a drink to add.
    Scans the drinks.json file for said drink and adds it to the drinks.json file if it doesn't already exist.\n
    Asks for the assumed frequency of each drink being requested.

    Args:
        added_drinks: List of already added drinks.

    Returns:
        tuple[Drink.Drink, Frequency]: The added drink and its frequency.
    """
    drink_name = input("Enter a drink to add:\n").upper()

    saved_drinks = []

    if Lib.drinks_file.exists():
        try:
            with open("drinks.json", "r") as f:
                saved_drinks = json.load(f)
        except json.JSONDecodeError:
            saved_drinks = []

    if saved_drinks:
        for drink in added_drinks:
            if drink[0].name == drink_name:
                overwrite = input(f"{drink_name} has already been added to this event. Overwrite? [Y]\n")
                if overwrite.upper() == "Y":
                    added_drinks.remove(drink)
                    frequency = get_frequency()
                    return drink[0], frequency
                else:
                    added_drinks.remove(drink)
                    return drink

        for d in saved_drinks:
            if d["name"].upper() == drink_name:
                frequency = get_frequency()
                return Drink.Drink.from_dict(d), frequency
            else:
                continue

    frequency = get_frequency()
    return Lib.save_drink(drink_name, saved_drinks), frequency

def calc(drinks: list[tuple[Drink.Drink, Frequency]], total_drinks: float) -> list[tuple[float, str]]:
    high_frequency_drinks = []
    medium_frequency_drinks = []
    low_frequency_drinks = []
    for drink in drinks:
        match drink[1]:
            case Frequency.MEDIUM:
                medium_frequency_drinks.append(drink[0])
            case Frequency.HIGH:
                high_frequency_drinks.append(drink[0])
            case Frequency.LOW:
                low_frequency_drinks.append(drink[0])

    drinks_count = len(drinks)
    drink_probability = 1 / drinks_count
    if high_frequency_drinks:
        collected_ingredients_h = Lib.scale_ingredients(
            Lib.collect_ingredients(high_frequency_drinks),
            drink_probability * Frequency.HIGH.value * total_drinks,
        )
    else:
        collected_ingredients_h = []
    if medium_frequency_drinks:
        collected_ingredients_m = Lib.scale_ingredients(
            Lib.collect_ingredients(medium_frequency_drinks),
            drink_probability * Frequency.MEDIUM.value * total_drinks,
        )
    else:
        collected_ingredients_m = []
    if low_frequency_drinks:
        collected_ingredients_l = Lib.scale_ingredients(
            Lib.collect_ingredients(low_frequency_drinks),
            drink_probability * Frequency.LOW.value * total_drinks,
        )
    else:
        collected_ingredients_l = []

    all_ingredients = collected_ingredients_m
    Lib.merge_ingredient_lists(all_ingredients, collected_ingredients_h)
    Lib.merge_ingredient_lists(all_ingredients, collected_ingredients_l)
    return all_ingredients

def run() -> list[tuple[float, str]]:
    """
    Runs the advanced drink calculator.

    Returns:
        list[tuple[float, str]]: The result of the calculation as a list.
    """
    print("-- ADVANCED DRINK CALCULATOR --\n")
    number_of_participants = Lib.get_positive_int("Enter the number of participants:")
    duration = Lib.get_positive_float("Enter the event duration in HOURS:")

    low_drinking_frequency = Lib.get_positive_float("Enter drinks per hour for light drinkers:")
    medium_drinking_frequency = Lib.get_positive_float("Enter drinks per hour for regular drinkers:")
    high_drinking_frequency = Lib.get_positive_float("Enter drinks per hour for heavy drinkers:")

    share_of_light_drinkers = Lib.get_percentage("Enter the share of light drinkers among participants in decimals:")
    while True:
        share_of_heavy_drinkers = Lib.get_percentage("Enter the share of heavy drinkers among participants in decimals:")
        if share_of_heavy_drinkers + share_of_light_drinkers <= 1:
            break
        else:
            print("Invalid share.")
            continue
    share_of_regular_drinkers = 1 - share_of_light_drinkers - share_of_heavy_drinkers

    total_drinks = (
            share_of_light_drinkers * number_of_participants * low_drinking_frequency
            + share_of_regular_drinkers * number_of_participants * medium_drinking_frequency
            + share_of_heavy_drinkers * number_of_participants * high_drinking_frequency
    ) * duration

    drinks = [add_drink([])]
    while True:
        user_input = input(f"Add another drink? [Y]\n")
        if user_input == "Y" or user_input == "y":
            drinks.append(add_drink(drinks))
        else:
            break

    result = calc(drinks, total_drinks)
    return result