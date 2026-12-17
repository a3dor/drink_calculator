class Drink:
    def __init__(self, name: str):
        self.name = name.upper()
        self.ingredients = []

    def to_dict(self):
        return {
            "name": self.name,
            "ingredients": self.ingredients,
        }

    @classmethod
    def from_dict(cls, data):
        drink = cls(data["name"])
        drink.ingredients = data["ingredients"]
        return drink

    def add_ingredient(self, amount, name):
        self.ingredients.append((amount, name))