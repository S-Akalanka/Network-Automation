import argparse
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font


def detect_vendor(config_text: str) -> str:
    """Detect vendor from config content.
    Cisco prompts end in '#' and use 'hostname';
    Huawei prompts are wrapped in <> or [] and use 'sysname'."""
    if re.search(r"^hostname\s+\S+", config_text, re.MULTILINE) or "#show" in config_text:
        return "Cisco"
    if re.search(r"^sysname\s+\S+", config_text, re.MULTILINE) or re.search(r"^[<\[]\S+[>\]]", config_text, re.MULTILINE):
        return "Huawei"
    return "Unknown"


def extract_interfaces(config_text: str, vendor: str) -> list[dict]:
    """Extract (interface, description, vrf) for each interface block."""
    vrf_keyword = "vrf forwarding" if vendor == "Cisco" else "ip binding vpn-instance"

    records = []
    blocks = re.split(r"^interface\s+", config_text, flags=re.MULTILINE)[1:]

    for block in blocks:
        interface_name = block.splitlines()[0].strip()

        description_match = re.search(r"description\s+(.+)", block)
        description = description_match.group(1).strip() if description_match else ""

        vrf_match = re.search(rf"{vrf_keyword}\s+(\S+)", block)
        vrf = vrf_match.group(1) if vrf_match else ""

        records.append({
            "interface": interface_name,
            "description": description,
            "vrf": vrf,
            "vendor": vendor,
        })

    return records


def process_file(path: Path) -> list[dict]:
    try:
        config_text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError as e:
        print(f"Skipping {path}: {e}")
        return []

    if not config_text.strip():
        print(f"Skipping {path}: empty file")
        return []

    vendor = detect_vendor(config_text)
    if vendor == "Unknown":
        print(f"Warning: could not detect vendor for {path}")

    return extract_interfaces(config_text, vendor)


def write_excel(records: list[dict], output_path: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Sub-Interfaces"

    headers = ["Main Interface", "Description", "VRF", "Vendor"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for r in records:
        ws.append([r["interface"], r["description"], r["vrf"], r["vendor"]])

    for col in ws.columns:
        width = max(len(str(cell.value)) for cell in col) + 2
        ws.column_dimensions[col[0].column_letter].width = width

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_files", nargs="+", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("output.xlsx"))
    args = parser.parse_args()

    all_records = []
    for path in args.input_files:
        all_records.extend(process_file(path))

    if not all_records:
        print("No records extracted.")
        return

    write_excel(all_records, args.output)
    print(f"Wrote {len(all_records)} records to {args.output}")


if __name__ == "__main__":
    main()
