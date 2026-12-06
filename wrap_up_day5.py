from build_day5_reveal import build_day5_reveal


def wrap_up_day5(
    key_path: str = "day5_solution_key.json",
    out_path: str = "day5_reveal_message.txt",
    schedule_path: str = "master_schedule.json",
    day5_date_str: str | None = None,
) -> str:
    reveal_text = build_day5_reveal(
        key_path=key_path,
        out_path=out_path,
        schedule_path=schedule_path,
        append_to_schedule=True,
        day5_date_str=day5_date_str,
    )
    print(f"Day 5 reveal written to {out_path} and appended to {schedule_path}.")
    return reveal_text


if __name__ == "__main__":
    wrap_up_day5()
