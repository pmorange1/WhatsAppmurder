from datetime import datetime
from dispatch_due_batch import dispatch_due_batch
from wrap_up_day5 import wrap_up_day5


def finalize_and_dispatch_day5(
    cutoff: str | datetime | None = None,
    day5_date_str: str | None = None,
    mark_as_sent: bool = True,
) -> tuple[list[dict], str]:
    wrap_up_day5(day5_date_str=day5_date_str)
    batch, formatted = dispatch_due_batch(
        cutoff=cutoff,
        mark_as_sent=mark_as_sent,
    )
    print(f"Finalized Day 5 reveal and formatted {len(batch)} due drop(s) in due_now_formatted.txt.")
    return batch, formatted


if __name__ == "__main__":
    finalize_and_dispatch_day5()
