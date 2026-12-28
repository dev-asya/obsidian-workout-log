"""Tidies the workout logs and makes sure every exercise has its own page.

Run it from Obsidian by clicking the link in "Gym Log", or with:
    python "Exercise Seperator.py"

It only needs Python 3 (no extra packages), it can be run from any folder, and it is
safe to run as often as you like: anything that is already correct is left alone.

What it does:
  1. Upgrades old workout logs so Obsidian can use them without plugins:
       exercise: " Row"       ->  exercise: "[[Row]]"   (a link to the exercise page)
       sets: "2" / reps: "8"  ->  sets: 2 / reps: 8     (real numbers)
       type: " 2 Circuit"     ->  type: "2 Circuit"     (no stray spaces)
       weight: "29"           ->  weight: 29
       weight: "155 lbs"      ->  weight_lbs: 155       (converted to kg live in Obsidian)
     Anything it does not recognise is left exactly as it was.
  2. Creates a page in "Exercises" for every logged exercise that does not have one,
     using "Log/templates/exercise_page.md". Pages that have content are never changed.
"""

import os
import re
import sys
from pathlib import Path
from urllib.parse import quote_plus

VAULT = Path(__file__).resolve().parent
WORKOUTS_FOLDER = VAULT / "Log" / "workouts"
EXERCISES_FOLDER = VAULT / "Exercises"
PAGE_TEMPLATE = VAULT / "Log" / "templates" / "exercise_page.md"

# The properties block at the top of a note, between the two "---" lines
FRONTMATTER = re.compile(r"\A\ufeff?---[ \t]*\r?\n(.*?)^---[ \t]*(?:\r?\n|\Z)", re.DOTALL | re.MULTILINE)
# Characters that cannot be used in a file name or in an Obsidian link
NOT_ALLOWED_IN_NAME = re.compile(r'[\\/:*?"<>|#^\[\]]')
# "29", "13.5", "13,5", "70 kg", "155 lbs", "155 pounds", "155#"
WEIGHT = re.compile(r"((?:0|[1-9]\d*)(?:\.\d+|,\d{1,2})?)\s*(?:(lbs?|pounds?|#)|kgs?|kilos?|kilograms?)?\.?", re.IGNORECASE)


def read(path):
    # newline="" keeps the file's own line endings
    with open(path, encoding="utf-8", newline="") as file:
        return file.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(text)


def get_property(properties, name):
    """Return the text of a one-line property without its quotes, or None if it is missing."""
    match = re.search(rf"^{name}:[ \t]*(.*?)[ \t]*\r?$", properties, re.MULTILINE)
    if not match:
        return None
    value = match.group(1)
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def set_property(properties, name, yaml_value):
    # [^\r\n]* leaves the line ending as it was
    return re.sub(rf"^{name}:[^\r\n]*", lambda _: f"{name}: {yaml_value}", properties, count=1, flags=re.MULTILINE)


def exercise_name(value):
    """'[[Exercises/Row|My row]]' -> 'Row',  ' Row' -> 'Row'"""
    value = value.strip()
    link = re.fullmatch(r"\[\[([^\[\]]+)\]\]", value)
    if link:
        target = re.split(r"[|#]", link.group(1))[0]
        value = target.split("/")[-1].strip()
        if value.lower().endswith(".md"):
            value = value[:-3]
    return value


def upgrade_properties(properties):
    exercise = get_property(properties, "exercise")
    if exercise and exercise.strip() and not exercise.strip().startswith("[["):
        if not NOT_ALLOWED_IN_NAME.search(exercise):
            properties = set_property(properties, "exercise", f'"[[{exercise.strip()}]]"')

    for name in ("sets", "reps"):
        value = get_property(properties, name)
        if value and re.fullmatch(r"\s*\d+\s*", value):
            if not re.search(rf"^{name}: \d+\r?$", properties, re.MULTILINE):
                properties = set_property(properties, name, int(value))

    workout_type = get_property(properties, "type")
    if workout_type and workout_type != workout_type.strip():
        properties = set_property(properties, "type", f'"{workout_type.strip()}"')

    return upgrade_weight(properties)


def upgrade_weight(properties):
    value = get_property(properties, "weight")
    match = WEIGHT.fullmatch(value.strip()) if value else None
    if not match:
        return properties
    number = match.group(1).replace(",", ".")
    if not match.group(2):
        if re.search(rf"^weight: {re.escape(number)}\r?$", properties, re.MULTILINE):
            return properties
        return set_property(properties, "weight", number)
    pounds = get_property(properties, "weight_lbs")
    if pounds is None:
        return re.sub(r"^weight:[^\r\n]*", f"weight_lbs: {number}", properties, count=1, flags=re.MULTILINE)
    if not pounds.strip():
        properties = set_property(properties, "weight_lbs", number)
        return re.sub(r"^weight:[^\r\n]*", "weight:", properties, count=1, flags=re.MULTILINE)
    return properties


def process_workouts():
    """Upgrade every log. Returns the exercise names found and the number of changed logs."""
    exercises = {}
    changed = 0
    for path in sorted(WORKOUTS_FOLDER.rglob("*.md")):
        text = read(path)
        match = FRONTMATTER.match(text)
        if not match:
            print(f"Skipped (no properties): {path.name}")
            continue

        properties = upgrade_properties(match.group(1))
        if properties != match.group(1):
            write(path, text[:match.start(1)] + properties + text[match.end(1):])
            changed += 1

        name = exercise_name(get_property(properties, "exercise") or "")
        if not name:
            print(f"Skipped (no exercise chosen): {path.name}")
        elif NOT_ALLOWED_IN_NAME.search(name):
            print(f"Skipped (exercise name cannot be used as a page name): {path.name}")
        else:
            exercises.setdefault(name.lower(), name)
    return sorted(exercises.values()), changed


def new_page(template, name):
    """Fill in the exercise page template for one exercise."""
    search = "https://www.youtube.com/results?search_query=" + quote_plus(f"{name} proper form")
    page = re.sub(r"^video:[^\r\n]*", lambda _: f'exercise: "[[{name}]]"\nvideo: {search}', template, count=1, flags=re.MULTILINE)
    return page


def create_pages(exercises):
    """Create the missing exercise pages, and fill in pages that were left empty."""
    template = read(PAGE_TEMPLATE)
    template_body = template[FRONTMATTER.match(template).end():]
    EXERCISES_FOLDER.mkdir(exist_ok=True)

    # Notes anywhere in the vault count, because Obsidian links find them by name
    existing = {
        path.stem.lower(): path
        for path in VAULT.rglob("*.md")
        if not any(part.startswith(".") for part in path.relative_to(VAULT).parts)
    }

    created = 0
    for name in exercises:
        if name.lower() not in existing:
            write(EXERCISES_FOLDER / f"{name}.md", new_page(template, name))
            print(f"Created: Exercises/{name}.md")
            created += 1

    for path in sorted(EXERCISES_FOLDER.glob("*.md")):
        text = read(path)
        properties = FRONTMATTER.match(text)
        if not text.strip():
            write(path, new_page(template, path.stem))
        elif properties and not text[properties.end():].strip():
            write(path, text[:properties.end()].rstrip() + "\n" + template_body)
        else:
            continue
        print(f"Filled in the empty page: Exercises/{path.name}")
    return created


def main():
    for needed in (WORKOUTS_FOLDER, PAGE_TEMPLATE):
        if not needed.exists():
            print(f"Cannot find {needed}\nKeep this script in the top folder of the vault.")
            return 1
    exercises, changed = process_workouts()
    created = create_pages(exercises)
    print(f"Done. {len(exercises)} exercises, {changed} logs upgraded, {created} pages created.")
    return 0


if __name__ == "__main__":
    if sys.stdout:
        sys.stdout.reconfigure(errors="replace")  # some Windows consoles cannot show every character
    exit_code = main()
    # When started by a click on Windows the window would close before it can be read
    if os.name == "nt" and sys.stdin and sys.stdin.isatty():
        input("Press Enter to close...")
    sys.exit(exit_code)
