#scoring.py

def calculate_marks(
        similarity,
        max_marks
):

    marks = (
        similarity
        *
        max_marks
    )

    return round(
        marks,
        2
    )

