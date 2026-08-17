from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]

STEPS = [
    ROOT / "src" / "analysis" / "build_phase4.py",
    ROOT / "src" / "analysis" / "export_phase4_powerbi.py",
]

def main():
    for script in STEPS:
        print(f"\n{'='*72}")
        print(f"RUNNING: {script.relative_to(ROOT)}")
        print(f"{'='*72}")
        subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)

    print("\nPhase 4 complete.")

if __name__ == "__main__":
    main()
