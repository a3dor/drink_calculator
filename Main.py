import EasyDrinkCalculator
import AdvancedDrinkCalculator
from pathlib import Path

import Lib

result_file = Path(__file__).parent / "result.txt"

def run_calculator() -> list[tuple[float, str]]:
    """
    Asks for user input, which calculator setting to use.
    """
    while True:
        chosen_calculator = input("Choose a setting: EASY (E) / ADVANCED (A)\n")
        match chosen_calculator:
            case "EASY" | "E" | "e":
                return EasyDrinkCalculator.run()
            case "ADVANCED" | "A" | "a":
                return AdvancedDrinkCalculator.run()
            case _:
                print("Invalid setting.")
                continue
    return []

def save_result(result):
    """
    Saves the given string to the result.txt file.

    Args:
        result (str): The string to save.
    """
    with open(result_file, "w") as f:
        f.write(result)
        print("Result saved in result.txt.")

def result_with_buffer(result, buffer) -> list[tuple[float, str]]:
    buffer = buffer / 100 + 1
    buffered_result = result
    return [(amount * buffer, name) for amount, name in buffered_result]

def main():
    result = run_calculator()
    result_as_string = Lib.format_result_as_string(result)
    print(result_as_string)
    add_buffer = input("Do you want to calculate a buffer? [Y]\n")
    if add_buffer == "Y" or add_buffer == "y":
        buffered_result = Lib.format_result_as_string(result_with_buffer(result, Lib.get_positive_int("Enter buffer in %:")))
        print(buffered_result)
        save = input("Do you want to save the result? [Y]\n")
        if save == "Y" or save == "y":
            save_result(f"{result_as_string}\n\nwith buffer:\n{buffered_result}")
    else:
        save = input("Do you want to save the result? [Y]\n")
        if save == "Y" or save == "y":
            save_result(result_as_string)
    input("Press Enter to exit...")

main()