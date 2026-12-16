def recite(start_verse, end_verse):
    animals = [
        "fly",
        "spider",
        "bird",
        "cat",
        "dog",
        "goat",
        "cow",
        "horse",
    ]

    comments = [
        "I don't know why she swallowed the fly. Perhaps she'll die.",
        "It wriggled and jiggled and tickled inside her.",
        "How absurd to swallow a bird!",
        "Imagine that, to swallow a cat!",
        "What a hog, to swallow a dog!",
        "Just opened her throat and swallowed a goat!",
        "I don't know how she swallowed a cow!",
        "She's dead, of course!",
    ]

    lines = []
    for verse in range(start_verse, end_verse + 1):
        animal = animals[verse - 1]
        lines.append(f"I know an old lady who swallowed a {animal}.")
        lines.append(comments[verse - 1])

        if verse == 8:
            break

        # Build the cumulative "swallowed X to catch Y" lines
        for i in range(verse - 1, 0, -1):
            if i == 1:
                lines.append("She swallowed the spider to catch the fly.")
            elif i == 2:
                lines.append(
                    "She swallowed the bird to catch the spider that wriggled and jiggled and tickled inside her."
                )
            else:
                lines.append(
                    f"She swallowed the {animals[i]} to catch the {animals[i - 1]}."
                )

        if 1 < verse < 8:
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")

        if verse < end_verse:
            lines.append("")

    return lines
