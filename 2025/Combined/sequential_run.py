
import subprocess, sys
from pathlib import Path

# ------------------------------------------------------------------
# 1.  Paths to the two tasks (relative to THIS file)  --------------
# ------------------------------------------------------------------
ROOT     = Path(__file__).resolve().parent          
BALLTASK = ROOT / "Ball Toss" / "vbtg.py"
GONOGO   = ROOT / "Go No-go"   / "gonogo.py"
BASELINE = ROOT / "Baseline" / "baseline.py"
TIKTOK = ROOT / "TikTok" / "custom_tiktok.py"
FREESOCIALMEDIA = ROOT / "Free Social Media" / "free_social_media.py"

TASKS = [BASELINE, BALLTASK, GONOGO, TIKTOK, FREESOCIALMEDIA]

# ------------------------------------------------------------------
# 2.  Helper to run one task and check exit code  -------------------
# ------------------------------------------------------------------
def run_task(script: Path):
    print(f"\nStarting {script.name} …")
    completed = subprocess.run(
        [sys.executable, str(script)],
        cwd=script.parent
        )
    if completed.returncode != 0:
        raise SystemExit(
            f"{script.name} failed (exit code {completed.returncode})."
        )

# ------------------------------------------------------------------
# 3.  Main sequence  ------------------------------------------------
# ------------------------------------------------------------------
if __name__ == "__main__":
    for task in TASKS:
        run_task(task)
    print("\nAll tasks finished successfully.")
