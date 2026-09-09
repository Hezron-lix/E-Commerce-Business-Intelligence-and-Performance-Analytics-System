# dashboard/compile_report.py
# Track 3 — pbi-tools Automated Compilation
# Patches absolute CSV paths into the model, then calls pbi-tools compile
# to produce dashboard/ecommerce_bi.pbit
#
# Usage:
#   python dashboard/compile_report.py
#
# Prerequisites:
#   1. Install pbi-tools:
#      winget install pbi-tools   (or)
#      choco install pbi-tools    (or download from https://pbi.tools/releases/)
#   2. Run the analytics pipeline first:
#      python -m src.analytics
#   3. Then run this script.
#
# Output:
#   dashboard/ecommerce_bi.pbit  -- open in Power BI Desktop, provide CSV paths,
#                                   refresh data, then File -> Save As -> .pbix

import sys
import os
import json
import shutil
import subprocess
import re

sys.stdout.reconfigure(encoding='utf-8')

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS  = os.path.join(ROOT, "outputs")
PBI_SRC  = os.path.join(ROOT, "dashboard", "pbi_source")
OUT_PBIT = os.path.join(ROOT, "dashboard", "ecommerce_bi.pbit")
MODEL    = os.path.join(PBI_SRC, "Model", "database.json")


def _log(msg):
    print(f"[compile] {msg}")


# ── Step 1: Check prerequisites ───────────────────────────────────────────────
def check_prerequisites():
    _log("Checking prerequisites...")

    # Check pbi-tools
    result = shutil.which("pbi-tools") or shutil.which("pbi-tools.exe")
    if not result:
        # Try common install locations
        candidates = [
            r"C:\ProgramData\chocolatey\bin\pbi-tools.exe",
            os.path.expanduser(r"~\AppData\Local\Microsoft\WindowsApps\pbi-tools.exe"),
        ]
        result = next((c for c in candidates if os.path.exists(c)), None)

    if not result:
        print()
        print("=" * 60)
        print("pbi-tools NOT FOUND. Install it first:")
        print()
        print("  Option A (winget):  winget install pbi-tools")
        print("  Option B (choco):   choco install pbi-tools")
        print("  Option C (direct):  https://pbi.tools/releases/")
        print("                      Download, unzip, add to PATH")
        print()
        print("After installing, re-run this script.")
        print("=" * 60)
        sys.exit(1)

    _log(f"pbi-tools found: {result}")

    # Check outputs exist
    required = [
        "analytics_output_rfm.csv",
        "analytics_output_seller.csv",
        "analytics_output_delivery.csv",
        "analytics_output_category.csv",
        "analytics_output_cohort.csv",
    ]
    missing = [f for f in required if not os.path.exists(os.path.join(OUTPUTS, f))]
    if missing:
        print(f"\n[ERROR] Missing output files: {missing}")
        print("Run: python -m src.analytics")
        sys.exit(1)

    _log("All output CSVs found.")
    return result   # path to pbi-tools binary


# ── Step 2: Patch absolute CSV paths into database.json ───────────────────────
def patch_model_paths():
    """
    Replace PATH_PLACEHOLDER_* tokens in database.json with the real
    absolute paths to the analytics CSVs, escaped for Power Query M strings.
    """
    _log("Patching CSV paths into Model/database.json...")

    path_map = {
        "PATH_PLACEHOLDER_rfm":      os.path.join(OUTPUTS, "analytics_output_rfm.csv"),
        "PATH_PLACEHOLDER_seller":   os.path.join(OUTPUTS, "analytics_output_seller.csv"),
        "PATH_PLACEHOLDER_delivery": os.path.join(OUTPUTS, "analytics_output_delivery.csv"),
        "PATH_PLACEHOLDER_category": os.path.join(OUTPUTS, "analytics_output_category.csv"),
        "PATH_PLACEHOLDER_cohort":   os.path.join(OUTPUTS, "analytics_output_cohort.csv"),
    }

    with open(MODEL, "r", encoding="utf-8") as f:
        content = f.read()

    for placeholder, abs_path in path_map.items():
        # Power Query M uses forward slashes on all platforms
        pq_path = abs_path.replace("\\", "\\\\")
        content = content.replace(placeholder, pq_path)
        _log(f"  {placeholder} -> {abs_path}")

    # Write patched version to a temp copy (don't modify the source)
    patched_model = MODEL.replace("database.json", "database_patched.json")
    with open(patched_model, "w", encoding="utf-8") as f:
        f.write(content)

    # Temporarily replace
    backup = MODEL + ".bak"
    shutil.copy2(MODEL, backup)
    shutil.copy2(patched_model, MODEL)
    os.remove(patched_model)

    _log("Paths patched successfully.")
    return backup   # path to backup so we can restore after compile


# ── Step 3: Call pbi-tools compile ────────────────────────────────────────────
def compile_pbit(pbi_tools_path: str):
    _log(f"Compiling {PBI_SRC} -> {OUT_PBIT}")
    cmd = [
        pbi_tools_path,
        "compile", PBI_SRC,
        "-format", "PBIT",
        "-outPath", OUT_PBIT,
    ]
    _log(f"Command: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        print(f"\n[ERROR] pbi-tools exited with code {result.returncode}")
        print("Common causes:")
        print("  - Layout JSON has unsupported visual properties for your Power BI version")
        print("  - Model JSON has a syntax error")
        print("  - pbi-tools version mismatch")
        print()
        print("Fallback: use docs/powerbi_build_guide.md to build the .pbix manually.")
        return False

    return True


# ── Step 4: Restore original model ───────────────────────────────────────────
def restore_model(backup_path: str):
    if os.path.exists(backup_path):
        shutil.copy2(backup_path, MODEL)
        os.remove(backup_path)
        _log("Restored original database.json (paths removed).")


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("Track 3 — pbi-tools Compile")
    print(f"Source: {PBI_SRC}")
    print(f"Output: {OUT_PBIT}")
    print("=" * 60)

    pbi_tools = check_prerequisites()
    backup    = patch_model_paths()

    try:
        success = compile_pbit(pbi_tools)
    finally:
        restore_model(backup)   # always restore, even on error

    if success and os.path.exists(OUT_PBIT):
        size_kb = os.path.getsize(OUT_PBIT) / 1024
        print()
        print("=" * 60)
        print(f"SUCCESS: {OUT_PBIT} ({size_kb:.1f} KB)")
        print()
        print("NEXT STEPS:")
        print("  1. Open Power BI Desktop")
        print(f"  2. File -> Open -> {OUT_PBIT}")
        print("  3. Power BI will prompt for the CSV file paths.")
        print("     Point each parameter to the corresponding file in outputs/:")
        print(f"       RFM_PATH      -> {os.path.join(OUTPUTS, 'analytics_output_rfm.csv')}")
        print(f"       SELLER_PATH   -> {os.path.join(OUTPUTS, 'analytics_output_seller.csv')}")
        print(f"       DELIVERY_PATH -> {os.path.join(OUTPUTS, 'analytics_output_delivery.csv')}")
        print(f"       CATEGORY_PATH -> {os.path.join(OUTPUTS, 'analytics_output_category.csv')}")
        print(f"       COHORT_PATH   -> {os.path.join(OUTPUTS, 'analytics_output_cohort.csv')}")
        print("  4. Click Refresh. All 5 tables will load.")
        print("  5. File -> Save As -> dashboard/ecommerce_bi.pbix")
        print()
        print("  The .pbix will contain cached data and all measures.")
        print("  Compare it against your hand-built version from the build guide.")
        print("=" * 60)
    else:
        print()
        print("Compile failed or .pbit not created.")
        print("Fallback path: follow docs/powerbi_build_guide.md to build manually.")
        sys.exit(1)


if __name__ == "__main__":
    main()
