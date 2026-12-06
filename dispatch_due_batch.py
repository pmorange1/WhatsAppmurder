import json
from datetime import datetime
from pathlib import Path


def load_sent_ids(state_path: str = "sent_drops.json") -> set[str]:
    path = Path(state_path)
    if not path.exists():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return {str(item) for item in data}
    if isinstance(data, dict) and isinstance(data.get("sent_ids"), list):
        return {str(item) for item in data["sent_ids"]}
    return set()


def record_sent_ids(
    drop_ids: list[str] | set[str],
    state_path: str = "sent_drops.json",
) -> set[str]:
    path = Path(state_path)
    existing = load_sent_ids(state_path)
    updated = existing | {str(drop_id) for drop_id in drop_ids if drop_id}

    payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sent_ids": sorted(updated),
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return updated


def get_due_drops(
    cutoff: str | datetime,
    schedule_path: str = "master_schedule.json",
    sent_ids: set[str] | None = None,
) -> list[dict]:
    if isinstance(cutoff, datetime):
        cutoff_dt = cutoff
    else:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                cutoff_dt = datetime.strptime(cutoff.strip(), fmt)
                break
            except ValueError:
                continue
        else:
            raise ValueError(
                f"Invalid cutoff format {cutoff!r}. Use 'YYYY-MM-DD HH:MM' or a datetime."
            )

    already_sent = sent_ids or set()
    schedule = json.loads(Path(schedule_path).read_text(encoding="utf-8"))

    due: list[dict] = []
    for entry in schedule:
        send_at_raw = entry.get("send_at", "")
        if not send_at_raw:
            continue
        if entry.get("id") in already_sent:
            continue

        entry_dt = datetime.strptime(send_at_raw.strip(), "%Y-%m-%d %H:%M")
        if entry_dt <= cutoff_dt:
            due.append(entry)

    due.sort(key=lambda item: item["send_at"])
    return due


def format_due_drops_text(
    due_path: str = "due_now.json",
    out_path: str = "due_now_formatted.txt",
) -> str:
    drops = json.loads(Path(due_path).read_text(encoding="utf-8"))
    if not drops:
        text = "No due drops to send."
        Path(out_path).write_text(text, encoding="utf-8")
        return text

    blocks: list[str] = []
    for idx, item in enumerate(drops, start=1):
        send_at = item.get("send_at", "Unknown time")
        target_type = item.get("target_type", "unknown")
        recipient_name = item.get("recipient_name", "")
        phone = item.get("phone", "")

        if target_type == "dm":
            target_label = f"DM -> {recipient_name}" + (f" ({phone})" if phone else "")
        else:
            target_label = "GROUP CHAT"

        message = item.get("message", "").strip()
        block = (
            f"=== DROP {idx} ===\n"
            f"Time: {send_at}\n"
            f"Target: {target_label}\n\n"
            f"{message}"
        )
        blocks.append(block)

    formatted = "\n\n----------------------------------------\n\n".join(blocks)
    Path(out_path).write_text(formatted, encoding="utf-8")
    return formatted


def dispatch_due_batch(
    cutoff: str | datetime | None = None,
    schedule_path: str = "master_schedule.json",
    state_path: str = "sent_drops.json",
    due_json_path: str = "due_now.json",
    formatted_txt_path: str = "due_now_formatted.txt",
    mark_as_sent: bool = True,
) -> tuple[list[dict], str]:
    effective_cutoff = cutoff if cutoff is not None else datetime.now()
    sent_ids = load_sent_ids(state_path)
    due_drops = get_due_drops(
        effective_cutoff,
        schedule_path=schedule_path,
        sent_ids=sent_ids,
    )

    Path(due_json_path).write_text(json.dumps(due_drops, indent=2), encoding="utf-8")

    if mark_as_sent and due_drops:
        due_ids = [item["id"] for item in due_drops if item.get("id")]
        record_sent_ids(due_ids, state_path=state_path)

    formatted_text = format_due_drops_text(
        due_path=due_json_path,
        out_path=formatted_txt_path,
    )
    return due_drops, formatted_text


if __name__ == "__main__":
    batch, formatted = dispatch_due_batch()
    print(f"Dispatched {len(batch)} drop(s); updated sent_drops.json and wrote due_now_formatted.txt.")
