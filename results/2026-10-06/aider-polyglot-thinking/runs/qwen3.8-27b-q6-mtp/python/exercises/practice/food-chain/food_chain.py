def recite(start_verse, end_verse):
    animals = ["fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse"]

    comments = {
        "spider": "It wriggled and jiggled and tickled inside her.",
        "bird": "How absurd to swallow a bird!",
        "cat": "Imagine that, to swallow a cat!",
        "dog": "What a hog, to swallow a dog!",
        "goat": "Just opened her throat and swallowed a goat!",
        "cow": "I don't know how she swallowed a cow!",
        "horse": "She's dead, of course!",
    }

    lines = []
    for verse in range(start_verse, end_verse + 1):
        animal = animals[verse - 1]
        lines.append(f"I know an old lady who swallowed a {animal}.")

        if animal in comments:
            lines.append(comments[animal])

        if animal != "horse":
            for i in range(verse - 1, 0, -1):
                current = animals[i]
                previous = animals[i - 1]
                if current == "bird" and previous == "spider":
                    lines.append(
                        f"She swallowed the {current} to catch the {previous} "
                        f"that wriggled and jiggled and tickled inside her."
                    )
                else:
                    lines.append(f"She swallowed the {current} to catch the {previous}.")
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")

        if verse < end_verse:
            lines.append("")

    return lines
