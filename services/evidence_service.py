def build_source_index(pages):

    source_index = {}

    for page in pages:

        page_number = page["page_number"]

        for line in page["lines"]:

            line_number = line["line_number"]

            source_index[(page_number, line_number)] = (
                line["text"]
            )

    return source_index


def validate_source(source, source_index):

    key = (
        source["page_number"],
        source["line_number"]
    )

    original_text = source_index.get(key)

    if original_text is None:
        return False

    quote = source["quote"].strip()

    if not quote:
        return False

    return quote == original_text.strip()


def validate_analysis_evidence(analysis, pages):

    source_index = build_source_index(pages)

    categories = [
        "summary",
        "important_dates",
        "amounts",
        "obligations",
        "consequences",
        "warnings"
    ]

    errors = []

    for category in categories:

        for index, finding in enumerate(
            analysis.get(category, [])
        ):

            sources = finding.get("sources", [])

            if not sources:

                errors.append(
                    f"{category}[{index}]: Missing source evidence."
                )

                continue

            for source in sources:

                if not validate_source(source, source_index):

                    errors.append(
                        f"{category}[{index}]: Invalid evidence at "
                        f"Page {source['page_number']}, "
                        f"Line {source['line_number']}."
                    )

    return len(errors) == 0, errors