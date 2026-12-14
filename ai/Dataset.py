import json
class dataset:
    def __init__(self,filename):
        self.data = []
        self.filename = filename
        self.load_from_file()

    def add_data(self, features, target):
        self.data.append((features, target))

    def get_data(self):
        return self.data.copy()

    def save_to_file(self):
        with open(self.filename , "w") as file:
            json.dump(self.data, file)

    def load_from_file(self):
        try:
            with open(self.filename , "r") as file:
                self.data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            self.data = []