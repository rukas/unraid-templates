#!/usr/bin/env python3
"""Check the Unraid templates in this repository before they reach main.

Community Applications and dockerMan read the XML straight from main, so a broken file
reaches users as soon as it's merged. Run from the repository root:

    python3 scripts/validate_templates.py

Exits 1 and lists every problem it finds. Standard library only.
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Files fetched from this repository, e.g. TemplateURL and Icon.
RAW_URL = re.compile(r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/main/(.+)$")

REQUIRED_ELEMENTS = [
    "Name", "Repository", "Support", "Project", "Overview",
    "Category", "TemplateURL", "Icon",
]
CONFIG_TYPES = {"Port", "Path", "Variable", "Device", "Label"}
DISPLAY_VALUES = {"always", "always-hide", "advanced", "advanced-hide"}
BOOLEAN_ATTRS = ["Required", "Mask"]


def check_template(path, root, errors):
    def err(msg):
        errors.append(f"{path.name}: {msg}")

    for tag in REQUIRED_ELEMENTS:
        el = root.find(tag)
        if el is None or not (el.text or "").strip():
            err(f"<{tag}> is missing or empty")

    template_url = (root.findtext("TemplateURL") or "").strip()
    if template_url:
        m = RAW_URL.match(template_url)
        if not m:
            err(f"<TemplateURL> should be a raw.githubusercontent.com .../main/ URL: {template_url}")
        elif m.group(1) != path.name:
            err(f"<TemplateURL> points at {m.group(1)}, but this file is {path.name}")

    icon = (root.findtext("Icon") or "").strip()
    m = RAW_URL.match(icon)
    if m and not (ROOT / m.group(1)).is_file():
        err(f"<Icon> points at {m.group(1)}, which isn't in the repository")

    names, targets, ports = set(), set(), set()
    for i, cfg in enumerate(root.findall("Config"), start=1):
        name = cfg.get("Name", "").strip()
        label = f"Config '{name}'" if name else f"Config #{i}"
        ctype = cfg.get("Type", "")
        target = cfg.get("Target", "").strip()

        if not name:
            err(f"{label} has no Name")
        elif name in names:
            err(f"{label}: Name is used more than once")
        names.add(name)

        if ctype not in CONFIG_TYPES:
            err(f"{label}: Type '{ctype}' isn't one of {sorted(CONFIG_TYPES)}")
            continue

        # A Device field's Target is ignored by dockerMan; every other type needs one.
        if ctype != "Device":
            if not target:
                err(f"{label} has no Target")
            elif (ctype, target) in targets:
                err(f"{label}: {ctype} Target '{target}' is used more than once")
            targets.add((ctype, target))

        if ctype == "Port":
            if not target.isdigit() or not 1 <= int(target) <= 65535:
                err(f"{label}: Port Target '{target}' isn't a port number")
            else:
                ports.add(target)
            if cfg.get("Mode") not in ("tcp", "udp"):
                err(f"{label}: Port Mode should be tcp or udp, not '{cfg.get('Mode')}'")
        elif ctype == "Path":
            if target and not target.startswith("/"):
                err(f"{label}: Path Target '{target}' should be an absolute container path")
            if cfg.get("Mode") not in ("rw", "ro", "rw,slave", "ro,slave", "rw,shared", "ro,shared"):
                err(f"{label}: Path Mode '{cfg.get('Mode')}' isn't a valid access mode")
        elif ctype == "Variable":
            if target and not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", target):
                err(f"{label}: '{target}' isn't a valid environment variable name")

        display = cfg.get("Display", "")
        if display not in DISPLAY_VALUES:
            err(f"{label}: Display '{display}' isn't one of {sorted(DISPLAY_VALUES)}")
        for attr in BOOLEAN_ATTRS:
            if cfg.get(attr) not in ("true", "false"):
                err(f"{label}: {attr} should be true or false, not '{cfg.get(attr)}'")

    webui = (root.findtext("WebUI") or "").strip()
    for port in re.findall(r"\[PORT:(\d+)\]", webui):
        if port not in ports:
            err(f"<WebUI> uses [PORT:{port}], but no Port Config has Target {port}")


def main():
    files = sorted(ROOT.glob("*.xml"))
    if not files:
        print("No XML files found.")
        return 1

    errors = []
    templates = 0
    for path in files:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as e:
            errors.append(f"{path.name}: not valid XML: {e}")
            continue
        if root.tag == "Container":
            templates += 1
            check_template(path, root, errors)
        elif root.tag != "CommunityApplications":
            errors.append(f"{path.name}: root element is <{root.tag}>, expected <Container> or <CommunityApplications>")

    if errors:
        print(f"{len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {len(files)} file(s), {templates} template(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
