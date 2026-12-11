"""Row-count reconciliation between extract, transform and load."""


def reconcile(raw_rows, duplicate_rows, clean_rows, rejected_rows):
    """Every extracted row must be accounted for exactly once.

    raw = exact duplicates removed + clean rows + rejected rows
    Raises ValueError (so the pipeline fails loudly) when the counts do not add up.
    """
    accounted = duplicate_rows + clean_rows + rejected_rows
    if accounted != raw_rows:
        raise ValueError(
            f"Row counts do not reconcile: raw={raw_rows} but "
            f"duplicates({duplicate_rows}) + clean({clean_rows}) + rejected({rejected_rows}) = {accounted}"
        )
    return accounted
