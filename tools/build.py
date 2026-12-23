"""Makes domain-expiry-dates.oxt. It needs unoidl-write, from the SDK of LibreOffice (package libreoffice-dev)."""
import glob
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "dist", "domain-expiry-dates.oxt")
office = sys.argv[1] if len(sys.argv) > 1 else "/usr/lib/libreoffice"

os.makedirs(os.path.dirname(TARGET), exist_ok=True)
subprocess.run([os.path.join(office, "sdk/bin/unoidl-write"), os.path.join(office, "program/types.rdb"), os.path.join(office, "program/types/offapi.rdb"),
                os.path.join(ROOT, "types", "XDomainDates.idl"), os.path.join(ROOT, "extension", "domain_dates.rdb")], check=True)
with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as package:
    for path in sorted(glob.glob(os.path.join(ROOT, "extension", "**", "*"), recursive=True)):
        if os.path.isfile(path) and "__pycache__" not in path:
            package.write(path, os.path.relpath(path, os.path.join(ROOT, "extension")).replace(os.sep, "/"))
    package.write(os.path.join(ROOT, "LICENSE"), "LICENSE")
print(TARGET, os.path.getsize(TARGET), "bytes")
