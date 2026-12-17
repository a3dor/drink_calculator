import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
from pathlib import Path

# Import your existing modules
import Drink
import Lib
import EasyDrinkCalculator
import AdvancedDrinkCalculator


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Drink Calculator")
        self.geometry("600x500")
        self.minsize(550, 450)

        # Configure grid for dynamic resizing
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        # Container to hold all frames
        self.container = ttk.Frame(self)
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.columnconfigure(0, weight=1)
        self.container.rowconfigure(0, weight=1)

        # Dictionary to store all our pages
        self.frames = {}

        for F in (MainMenu, EasyModeFrame, AdvancedModeFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MainMenu")

    def show_frame(self, page_name):
        """Show a frame for the given page name"""
        frame = self.frames[page_name]
        # Reset the form if returning to it
        if hasattr(frame, 'reset'):
            frame.reset()
        frame.tkraise()


class MainMenu(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # UI Elements
        ttk.Label(self, text="🍹 Drink Calculator 🍹", font=("Helvetica", 24, "bold")).pack(pady=40)
        ttk.Label(self, text="Choose a calculation mode:", font=("Helvetica", 14)).pack(pady=10)

        ttk.Button(
            self, text="Easy Mode", width=20,
            command=lambda: controller.show_frame("EasyModeFrame")
        ).pack(pady=10, ipady=5)

        ttk.Button(
            self, text="Advanced Mode", width=20,
            command=lambda: controller.show_frame("AdvancedModeFrame")
        ).pack(pady=10, ipady=5)

        ttk.Button(
            self, text="Exit", width=20,
            command=self.quit
        ).pack(pady=20)


class EasyModeFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.drinks = []  # Stores Drink.Drink objects

        # Title & Back button
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", pady=10, padx=10)
        ttk.Button(top_frame, text="← Back", command=lambda: controller.show_frame("MainMenu")).pack(side="left")
        ttk.Label(top_frame, text="Easy Drink Calculator", font=("Helvetica", 16, "bold")).pack(side="left", padx=20)

        # Form Container
        form_frame = ttk.Frame(self)
        form_frame.pack(fill="x", padx=20, pady=10)

        self.entries = {}
        self.create_input(form_frame, "Number of participants:", "participants", 0)
        self.create_input(form_frame, "Event duration (HOURS):", "duration", 1)
        self.create_input(form_frame, "Average drinks per hour:", "frequency", 2)

        # Drinks List Section
        list_frame = ttk.LabelFrame(self, text="Selected Drinks")
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.drinks_listbox = tk.Listbox(list_frame, height=5)
        self.drinks_listbox.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(side="right", fill="y", padx=10, pady=10)

        ttk.Button(btn_frame, text="Add Drink", command=self.add_drink).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Remove Drink", command=self.remove_drink).pack(fill="x", pady=2)

        # Calculate Button
        ttk.Button(self, text="CALCULATE", command=self.calculate).pack(pady=20, ipady=5)

    def create_input(self, parent, label, key, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=5)
        ent = ttk.Entry(parent, width=15)
        ent.grid(row=row, column=1, sticky="e", pady=5, padx=10)
        self.entries[key] = ent

    def reset(self):
        for ent in self.entries.values():
            ent.delete(0, tk.END)
        self.drinks.clear()
        self.update_listbox()

    def update_listbox(self):
        self.drinks_listbox.delete(0, tk.END)
        for d in self.drinks:
            self.drinks_listbox.insert(tk.END, d.name)

    def add_drink(self):
        DrinkDialog(self, mode="EASY", on_add=self.on_drink_added)

    def on_drink_added(self, drink_data):
        self.drinks.append(drink_data)
        self.update_listbox()

    def remove_drink(self):
        selection = self.drinks_listbox.curselection()
        if selection:
            del self.drinks[selection[0]]
            self.update_listbox()

    def calculate(self):
        try:
            parts = int(self.entries["participants"].get())
            dur = float(self.entries["duration"].get())
            freq = float(self.entries["frequency"].get())

            if parts <= 0 or dur <= 0 or freq <= 0:
                raise ValueError("Values must be strictly positive.")

            if not self.drinks:
                messagebox.showwarning("Warning", "Please add at least one drink.")
                return

        except ValueError as e:
            messagebox.showerror("Input Error", f"Please enter valid positive numbers.\n({e})")
            return

        total_drinks = parts * dur * freq
        distributed_drinks = total_drinks / len(self.drinks)

        result = EasyDrinkCalculator.calc(self.drinks, distributed_drinks)
        ResultWindow(self, result)


class AdvancedModeFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.drinks = []  # Stores tuples (Drink.Drink, AdvancedDrinkCalculator.Frequency)

        # Title & Back button
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", pady=10, padx=10)
        ttk.Button(top_frame, text="← Back", command=lambda: controller.show_frame("MainMenu")).pack(side="left")
        ttk.Label(top_frame, text="Advanced Drink Calculator", font=("Helvetica", 16, "bold")).pack(side="left",
                                                                                                    padx=20)

        # Form Container
        form_frame = ttk.Frame(self)
        form_frame.pack(fill="x", padx=20)

        # 2-column layout for forms
        col1 = ttk.Frame(form_frame)
        col1.pack(side="left", fill="both", expand=True)
        col2 = ttk.Frame(form_frame)
        col2.pack(side="right", fill="both", expand=True)

        self.entries = {}
        self.create_input(col1, "Number of participants:", "participants", 0)
        self.create_input(col1, "Event duration (HOURS):", "duration", 1)
        self.create_input(col1, "Drinks/hr (Light):", "freq_light", 2)
        self.create_input(col1, "Drinks/hr (Regular):", "freq_reg", 3)
        self.create_input(col1, "Drinks/hr (Heavy):", "freq_heavy", 4)

        self.create_input(col2, "Share Light Drinkers (0.0-1.0):", "share_light", 0)
        self.create_input(col2, "Share Heavy Drinkers (0.0-1.0):", "share_heavy", 1)

        # Drinks List Section
        list_frame = ttk.LabelFrame(self, text="Selected Drinks & Frequencies")
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.drinks_listbox = tk.Listbox(list_frame, height=5)
        self.drinks_listbox.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(side="right", fill="y", padx=10, pady=10)

        ttk.Button(btn_frame, text="Add Drink", command=self.add_drink).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Remove Drink", command=self.remove_drink).pack(fill="x", pady=2)

        # Calculate Button
        ttk.Button(self, text="CALCULATE", command=self.calculate).pack(pady=10, ipady=5)

    def create_input(self, parent, label, key, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=2)
        ent = ttk.Entry(parent, width=10)
        ent.grid(row=row, column=1, sticky="e", pady=2, padx=5)
        self.entries[key] = ent

    def reset(self):
        for ent in self.entries.values():
            ent.delete(0, tk.END)
        self.drinks.clear()
        self.update_listbox()

    def update_listbox(self):
        self.drinks_listbox.delete(0, tk.END)
        for drink, freq in self.drinks:
            self.drinks_listbox.insert(tk.END, f"[{freq.name}] {drink.name}")

    def add_drink(self):
        DrinkDialog(self, mode="ADVANCED", on_add=self.on_drink_added)

    def on_drink_added(self, drink_data):
        self.drinks.append(drink_data)
        self.update_listbox()

    def remove_drink(self):
        selection = self.drinks_listbox.curselection()
        if selection:
            del self.drinks[selection[0]]
            self.update_listbox()

    def calculate(self):
        try:
            parts = int(self.entries["participants"].get())
            dur = float(self.entries["duration"].get())

            freq_l = float(self.entries["freq_light"].get())
            freq_m = float(self.entries["freq_reg"].get())
            freq_h = float(self.entries["freq_heavy"].get())

            share_l = float(self.entries["share_light"].get())
            share_h = float(self.entries["share_heavy"].get())

            if share_l + share_h > 1.0:
                raise ValueError("Total shares (Light + Heavy) cannot exceed 1.0.")
            if any(v < 0 for v in [parts, dur, freq_l, freq_m, freq_h, share_l, share_h]):
                raise ValueError("Values cannot be negative.")

            if not self.drinks:
                messagebox.showwarning("Warning", "Please add at least one drink.")
                return

        except ValueError as e:
            messagebox.showerror("Input Error", f"Please check your inputs.\n({e})")
            return

        share_reg = 1.0 - share_l - share_h

        total_drinks = (
                               share_l * parts * freq_l +
                               share_reg * parts * freq_m +
                               share_h * parts * freq_h
                       ) * dur

        result = AdvancedDrinkCalculator.calc(self.drinks, total_drinks)
        ResultWindow(self, result)


class DrinkDialog(tk.Toplevel):
    """Dialog to add a drink from the JSON DB or create a new one."""

    def __init__(self, parent, mode, on_add):
        super().__init__(parent)
        self.title("Add Drink")
        self.geometry("450x550")
        self.mode = mode
        self.on_add = on_add
        self.grab_set()  # Make it modal

        self.saved_drinks = []
        self.load_saved_drinks()

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # --- TAB 1: Select Existing ---
        self.tab_existing = ttk.Frame(notebook)
        notebook.add(self.tab_existing, text="Select Existing")

        self.existing_listbox = tk.Listbox(self.tab_existing)
        self.existing_listbox.pack(fill="both", expand=True, padx=10, pady=10)
        for d in self.saved_drinks:
            self.existing_listbox.insert(tk.END, d["name"])

        # Frequency selector for advanced mode
        self.freq_var = tk.StringVar(value="MEDIUM")
        if self.mode == "ADVANCED":
            f_frame = ttk.LabelFrame(self.tab_existing, text="Drink Frequency")
            f_frame.pack(fill="x", padx=10, pady=5)
            ttk.Radiobutton(f_frame, text="High", variable=self.freq_var, value="HIGH").pack(side="left", padx=10)
            ttk.Radiobutton(f_frame, text="Medium", variable=self.freq_var, value="MEDIUM").pack(side="left", padx=10)
            ttk.Radiobutton(f_frame, text="Low", variable=self.freq_var, value="LOW").pack(side="left", padx=10)

        ttk.Button(self.tab_existing, text="Add Selected", command=self.add_existing).pack(pady=10)

        # --- TAB 2: Create New ---
        self.tab_new = ttk.Frame(notebook)
        notebook.add(self.tab_new, text="Create New Drink")

        name_frame = ttk.Frame(self.tab_new)
        name_frame.pack(fill="x", padx=10, pady=10)
        ttk.Label(name_frame, text="Drink Name:").pack(side="left")
        self.new_name_ent = ttk.Entry(name_frame)
        self.new_name_ent.pack(side="left", fill="x", expand=True, padx=5)

        self.new_ingredients = []  # (amount, name)

        ing_frame = ttk.LabelFrame(self.tab_new, text="Ingredients")
        ing_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.ing_listbox = tk.Listbox(ing_frame)
        self.ing_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        ttk.Button(ing_frame, text="+ Add Ingredient", command=self.ask_ingredient).pack(pady=5)

        if self.mode == "ADVANCED":
            f_frame2 = ttk.LabelFrame(self.tab_new, text="Drink Frequency")
            f_frame2.pack(fill="x", padx=10, pady=5)
            ttk.Radiobutton(f_frame2, text="High", variable=self.freq_var, value="HIGH").pack(side="left", padx=10)
            ttk.Radiobutton(f_frame2, text="Medium", variable=self.freq_var, value="MEDIUM").pack(side="left", padx=10)
            ttk.Radiobutton(f_frame2, text="Low", variable=self.freq_var, value="LOW").pack(side="left", padx=10)

        ttk.Button(self.tab_new, text="Save & Add Drink", command=self.save_and_add_new).pack(pady=10)

    def load_saved_drinks(self):
        if Lib.drinks_file.exists():
            try:
                with open(Lib.drinks_file, "r") as f:
                    self.saved_drinks = json.load(f)
            except json.JSONDecodeError:
                self.saved_drinks = []

    def _get_frequency_enum(self):
        if self.mode != "ADVANCED":
            return None
        val = self.freq_var.get()
        if val == "HIGH": return AdvancedDrinkCalculator.Frequency.HIGH
        if val == "LOW": return AdvancedDrinkCalculator.Frequency.LOW
        return AdvancedDrinkCalculator.Frequency.MEDIUM

    def add_existing(self):
        selection = self.existing_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a drink.")
            return

        drink_dict = self.saved_drinks[selection[0]]
        drink_obj = Drink.Drink.from_dict(drink_dict)

        if self.mode == "EASY":
            self.on_add(drink_obj)
        else:
            self.on_add((drink_obj, self._get_frequency_enum()))
        self.destroy()

    def ask_ingredient(self):
        # Mini dialog for ingredient
        name = simpledialog.askstring("Ingredient", "Enter ingredient name:", parent=self)
        if not name: return
        amount = simpledialog.askinteger("Ingredient", "Enter amount in ml:", parent=self, minvalue=1)
        if not amount: return

        self.new_ingredients.append((amount, name.upper()))
        self.ing_listbox.insert(tk.END, f"{amount}ml - {name.upper()}")

    def save_and_add_new(self):
        name = self.new_name_ent.get().strip().upper()
        if not name:
            messagebox.showwarning("Warning", "Please enter a drink name.")
            return
        if not self.new_ingredients:
            messagebox.showwarning("Warning", "Please add at least one ingredient.")
            return

        # Create and Save
        new_drink = Drink.Drink(name)
        for amt, ing in self.new_ingredients:
            new_drink.add_ingredient(amt, ing)

        self.saved_drinks.append(new_drink.to_dict())
        with open(Lib.drinks_file, "w", encoding="utf-8") as f:
            json.dump(self.saved_drinks, f, indent=2, ensure_ascii=True)

        # Add to App
        if self.mode == "EASY":
            self.on_add(new_drink)
        else:
            self.on_add((new_drink, self._get_frequency_enum()))
        self.destroy()


class ResultWindow(tk.Toplevel):
    def __init__(self, parent, base_result):
        super().__init__(parent)
        self.title("Calculation Results")
        self.geometry("400x500")
        self.base_result = base_result
        self.buffered_result = base_result

        self.text_area = tk.Text(self, wrap="word", height=15, font=("Courier", 10))
        self.text_area.pack(fill="both", expand=True, padx=10, pady=10)

        self.update_text()

        # Buffer Section
        buf_frame = ttk.Frame(self)
        buf_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(buf_frame, text="Buffer (%):").pack(side="left")
        self.buf_ent = ttk.Entry(buf_frame, width=5)
        self.buf_ent.insert(0, "0")
        self.buf_ent.pack(side="left", padx=5)
        ttk.Button(buf_frame, text="Apply Buffer", command=self.apply_buffer).pack(side="left")

        ttk.Button(self, text="Save to result.txt", command=self.save_result).pack(pady=10)

    def apply_buffer(self):
        try:
            buf_val = int(self.buf_ent.get())
            if buf_val < 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive integer buffer.")
            return

        multiplier = buf_val / 100 + 1
        self.buffered_result = [(amt * multiplier, name) for amt, name in self.base_result]
        self.update_text()

    def update_text(self):
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, Lib.format_result_as_string(self.buffered_result))

    def save_result(self):
        # We save exactly how Main.py did it
        result_str = Lib.format_result_as_string(self.base_result)

        # If there's a buffer, Main.py appends it
        try:
            buf_val = int(self.buf_ent.get())
            if buf_val > 0:
                buf_str = Lib.format_result_as_string(self.buffered_result)
                result_str += f"\n\nwith buffer:\n{buf_str}"
        except:
            pass

        result_file = Path(__file__).parent / "result.txt"
        with open(result_file, "w", encoding="utf-8") as f:
            f.write(result_str)

        messagebox.showinfo("Success", "Results successfully saved to result.txt!")


if __name__ == "__main__":
    app = App()
    app.mainloop()