#!/usr/bin/env python3
"""Offline CIDR address-allocation review. Standard library only."""
import argparse
import ipaddress
import itertools
import json
from pathlib import Path

def review(rows):
    if not isinstance(rows, list):
        raise ValueError("expected JSON list")
    output, entries, findings = [], [], []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("allocation entry must be an object")
        ident, domain, prefix = row.get("id"), row.get("domain"), row.get("prefix")
        if not all(isinstance(x, str) and x.strip() for x in (ident, domain, prefix)):
            raise ValueError("id, domain and prefix are required")
        if ident in seen:
            raise ValueError("duplicate allocation id: " + ident)
        seen.add(ident)
        if "/" not in prefix or not prefix.rsplit("/",1)[-1].isdigit():
            raise ValueError("explicit numeric CIDR prefix required: " + prefix)
        network = ipaddress.ip_network(prefix, strict=False)
        canonical = network.with_prefixlen
        output.append({"id": ident, "domain": domain, "original": prefix,
                       "canonical": canonical, "version": network.version,
                       "total_addresses": str(network.num_addresses)})
        try:
            ipaddress.ip_network(prefix, strict=True)
        except ValueError:
            findings.append({"rule":"C01","severity":"REVIEW","kind":"HOST_BITS","id":ident})
        entries.append((ident, domain, network))
    for a, b in itertools.combinations(entries, 2):
        if a[2].version != b[2].version or not a[2].overlaps(b[2]):
            continue
        same = a[1] == b[1]
        findings.append({"rule":"C01","severity":"CONFLICT" if same else "REVIEW",
                         "kind": ("DUPLICATE" if a[2] == b[2] else "OVERLAP") if same else "CROSS_DOMAIN",
                         "ids": sorted([a[0],b[0]])})
    return {"allocations": output,"findings":findings}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    args=parser.parse_args()
    try:
        result=review(json.loads(args.file.read_text(encoding="utf-8")))
    except (ValueError,OSError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__ == "__main__":
    main()
