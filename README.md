# Network Automation

## Task 01

`extract_configs.py` reads Cisco and Huawei router config files and
writes their sub-interface details (interface, description, VRF,
vendor) to an Excel file.

Run:
```
pip install openpyxl
python extract_configs.py router_a.txt router_b.txt -o output.xlsx
```

Vendor is detected from config content: a `hostname` line or `#show`
in the text means Cisco; a `sysname` line or a `<...>`/`[...]` prompt
means Huawei.

Assumptions:
- Each interface block is terminated by the next `interface` line
  (regex split), matching the format of the provided sample configs.
- A config matching neither vendor's markers is logged as `Unknown`
  and skipped from vendor-specific VRF extraction.
- Missing description or VRF fields are left blank rather than
  causing an error.

## Task 02

`isp_troubleshooting_agent_prompt.md` - system prompt for an ISP
Network Troubleshooting AI Agent (role/scope, layer-by-layer
troubleshooting methodology, tool-use rules, fixed output format, one
worked example).
