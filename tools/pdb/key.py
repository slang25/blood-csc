#!/usr/bin/env python3
"""key.py FILE: a new pair of keys for a strong name, in a file as `sn -k` makes it. For tests only."""
import re, subprocess, sys
text = subprocess.run("openssl genrsa 1024 2>/dev/null | openssl rsa -text -noout 2>/dev/null", shell=True, capture_output=True, text=True, check=True).stdout
part = {k: int(re.sub(r"[\s:]", "", v), 16) for k, v in re.findall(r"^(\w+):((?:\n\s+[0-9a-f:]+)+)", text, re.M)}
out = bytes([7, 2, 0, 0, 0, 0x24, 0, 0]) + b"RSA2" + (1024).to_bytes(4, "little") + (65537).to_bytes(4, "little")
for name, size in (("modulus", 128), ("prime1", 64), ("prime2", 64), ("exponent1", 64), ("exponent2", 64), ("coefficient", 64), ("privateExponent", 128)):
    out += part[name].to_bytes(size, "little")
open(sys.argv[1], "wb").write(out)
