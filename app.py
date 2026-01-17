from flask import Flask, render_template, request, redirect, url_for
import json, os
from datetime import date
from data.livestockbreed import SPECIES_BREEDS
from data.livestockstatus import ANIMAL_STATUSES

app = Flask(__name__)

DATA_DIR = "data"
ANIMALS_FILE = f"{DATA_DIR}/animals.json"
CHORES_FILE = f"{DATA_DIR}/chores.json"
LOGS_FILE = f"{DATA_DIR}/logs.json"


# -----------------------
# Utilities
# -----------------------

def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def init_data():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(ANIMALS_FILE):
        save_json(ANIMALS_FILE, {})
    if not os.path.exists(CHORES_FILE):
        save_json(CHORES_FILE, {})
    if not os.path.exists(LOGS_FILE):
        save_json(LOGS_FILE, {})


# -----------------------
# Routes
# -----------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/animals", methods=["GET", "POST"])
def animals():
    animals_data = load_json(ANIMALS_FILE, {})

    edit_mode = request.form.get("edit_mode") == "true"
    original_tracker = request.form.get("original_tracker")

    if request.method == "POST":
        # Prevent saving empty animals
        species = request.form.get("species", "").strip()
        breed = request.form.get("breed", "").strip()
        tracker_id = request.form.get("tracker_id", "").strip()

        if not (species and breed and tracker_id):
            # Return page with a message instead of saving
            return render_template(
                "animals.html",
                animals=animals_data,
                species_breeds=SPECIES_BREEDS,
                statuses=ANIMAL_STATUSES,
                error="Species, Breed, and Tracker ID are required."
            )

        if edit_mode:
            # Update existing animal
            for species_key, animal_list in animals_data.items():
                for animal in animal_list:
                    if animal.get("tracker_id") == original_tracker:
                        animal.update({
                            "species": species,
                            "breed": breed,
                            "birth_date": request.form.get("birth_date", ""),
                            "sex": request.form.get("sex", ""),
                            "name": request.form.get("name", ""),
                            "tracker_id": tracker_id,
                            "status": request.form.get("status", ""),
                            "next_appointment": request.form.get("next_appointment", ""),
                            "notes": request.form.get("notes", "")
                        })

                        # Move to new species if changed
                        if species_key != species:
                            animal_list.remove(animal)
                            animals_data.setdefault(species, []).append(animal)

                        save_json(ANIMALS_FILE, animals_data)
                        return redirect(url_for("animals"))

        else:
            # Add new animal
            new_animal = {
                "species": species,
                "breed": breed,
                "birth_date": request.form.get("birth_date", ""),
                "sex": request.form.get("sex", ""),
                "name": request.form.get("name", ""),
                "tracker_id": tracker_id,
                "status": request.form.get("status", ""),
                "next_appointment": request.form.get("next_appointment", ""),
                "notes": request.form.get("notes", ""),
                "active": True
            }

            animals_data.setdefault(species, []).append(new_animal)
            save_json(ANIMALS_FILE, animals_data)
            return redirect(url_for("animals"))

    # GET request always returns this
    return render_template(
        "animals.html",
        animals=animals_data,
        species_breeds=SPECIES_BREEDS,
        statuses=ANIMAL_STATUSES
    )






@app.route("/chores", methods=["GET", "POST"])
def chores():
    chores_data = load_json(CHORES_FILE, {})
    animals = load_json(ANIMALS_FILE, {})

    if request.method == "POST":
        species = request.form["species"]
        category = request.form["category"]
        name = request.form["name"]
        time = request.form.get("time", "")

        chores_data.setdefault(species, {})
        chores_data[species].setdefault(category, [])

        chores_data[species][category].append({
            "name": name,
            "time": time,
            "active": True
        })

        save_json(CHORES_FILE, chores_data)
        return redirect(url_for("chores"))

    return render_template(
        "chores.html",
        chores=chores_data,
        species=list(animals.keys())
    )


@app.route("/checklist", methods=["GET", "POST"])
def checklist():
    today = str(date.today())
    chores = load_json(CHORES_FILE, {})
    logs = load_json(LOGS_FILE, {})

    logs.setdefault(today, {})

    if request.method == "POST":
        for category, chore_list in chores.items():
            logs[today].setdefault(category, {})
            for chore in chore_list:
                logs[today][category][chore] = (
                    request.form.get(f"{category}_{chore}") == "on"
                )

        save_json(LOGS_FILE, logs)
        return redirect(url_for("checklist"))

    return render_template(
        "checklist.html",
        chores=chores,
        logs=logs[today]
    )


# -----------------------
# App start
# -----------------------

if __name__ == "__main__":
    init_data()
    app.run(debug=True)
