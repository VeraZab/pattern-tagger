"""Record the accept or reject decision for a generated image, with a one-line reason.

    python -m shared.step0_designs.review_image 59 accept "on slot, original, flat artwork"
    python -m shared.step0_designs.review_image 59 reject "reads boho, not modern"
    python -m shared.step0_designs.review_image          # list images still waiting for a decision

Judged only against the acceptance rule (first_try/plan.md, "Accepting images"): the
image matches its slot, is original, and is flat artwork. Seams and tagger
results never count. Rejecting a slot image moves it (and its .json) to
data/synthetic/rejected/, so the slot can be generated again; the log keeps it.
"""

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from shared.step0_designs.generate_image import ATTEMPTS

ROOT = Path(__file__).parents[2]
REJECTED = ROOT / "data" / "synthetic" / "rejected"


def main() -> None:
    rows = [json.loads(line) for line in ATTEMPTS.read_text().splitlines() if line.strip()] if ATTEMPTS.exists() else []
    if len(sys.argv) == 1:
        for r in rows:
            if r["decision"] is None:
                print(r["name"], r["image"])
        return
    if len(sys.argv) != 4 or sys.argv[2] not in ("accept", "reject"):
        sys.exit(__doc__)
    name, decision, reason = sys.argv[1], sys.argv[2], sys.argv[3]
    pending = [r for r in rows if r["name"] == name and r["decision"] is None]
    if not pending:
        sys.exit(f"no image named {name} is waiting for a decision")
    row = pending[-1]
    row.update(decision=decision, reason=reason, decided=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    image = ROOT / row["image"]
    if decision == "reject" and image.parent.parent.name == "images":
        REJECTED.mkdir(parents=True, exist_ok=True)
        stamp = row["created"][:19].replace(":", "").replace("-", "")
        for src in (image, image.with_suffix(".json")):
            dest = REJECTED / f"{src.stem}_{stamp}{src.suffix}"
            shutil.move(src, dest)
        row["image"] = str((REJECTED / f"{image.stem}_{stamp}.png").relative_to(ROOT))
    ATTEMPTS.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{name}: {decision} ({reason})")


if __name__ == "__main__":
    main()
