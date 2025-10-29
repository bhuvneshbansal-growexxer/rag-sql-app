import json

def save_json(file_name , json_data):
        with open(file_name, "w") as file:
            json.dump(json_data, file, indent=4)