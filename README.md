# CIDR change-review: offline Knowledge Image and receipt demonstration

**Entry for Knolo Challenge #294, Lane 3.** A compact agent reference for reviewing an address-allocation plan before moving a subnet or creating a new network. It does not scan, access, or modify any network.

## Why this pack

Operations agents must distinguish intersecting allocations, duplicates, adjacency and effective isolation. A mistaken address plan can cause connectivity problems. The reusable rules in `skills/cidr-change-review/SKILL.md` give three documented review points: C01 (prefix overlap and canonical form), C02 (address cardinality, not lease availability), and C03 (evidence and authorization boundaries).

The independent, standard-library Python checker operates on explicit JSON inputs and reports findings rather than applying a config. The fixture uses documentation-only IP ranges from RFC 5737 and RFC 3849; no customer data, private context, credentials, or transcript is present. In the worked example, a proposed allocation represented by `192.0.2.42/27` has host bits set. Its normalized interval overlaps the office allocation in the same domain. A neighboring interval is not an overlap. Separate-domain intersections require a review note, not a claim of proven isolation. An equivalent IPv6 spelling is correctly recognized as a duplicate.

```sh
python3 -m unittest -v
python3 review.py sample.json
```

Six unit tests cover the fixture, adjacency, mixed IP families, IPv6 single-address cardinality, invalid entries and duplicate IDs. The checker reports the total number of addresses as a decimal string (avoiding integer precision issues in consumers such as JavaScript). It intentionally does not determine usable hosts, routing policy or DHCP lease counts.

## Reproduce the Knowledge Image and portable proof

Requirements: Python 3, Node.js, npm, and a shell. Tested with Node 24 and the following contest-pinned versions.

```sh
npm install --save-exact --ignore-scripts @knolo/cli@6.2.11 @knolo/box@0.1.2 @knolo/mcp@0.2.4
./reproduce.sh
```

The script runs the tests, checks the existing receipt, builds a fresh skills-only V5 image in a separate temporary publisher home, exports it, mounts it in a separate receiver home, and obtains a real `knolo_search` result over MCP stdio. The query is public: “CIDR overlap review.” It checks the rule C01 hit and reads the chunk with `knolo_get`. After `knolo_verify`, the script exports the query receipt with caller redaction, checks it with `knolo receipt verify`, and produces `knolo receipt cite`. It also checks that a mutated copy of the image is rejected. No account, private scopes, network access after dependency installation, or publication is needed. A fresh build may have different byte pins because metadata can change; the script uses the newly generated pin for its fresh proof.

To validate the **shipped** image and receipt without rebuilding:

```sh
./node_modules/.bin/knolo receipt verify image/receipt.json --pack image/skills.v5
./node_modules/.bin/knolo receipt cite image/receipt.json --pack image/skills.v5
```

### Observed proof (bundled image)

- SHA-256 bytes: `a0d528ca0393485aaaba1960620369a662ee0a15eacdb232c87a80300ffb298c`
- State root: `sha256-86c5d7264760066a2e5fcfd4f5bb4cedcc098d13abd168cfbe93c2a4564d09e1`
- Query receipt: `qr_f4e25ef562de4385b6e61ac8`
- Receipt verifier: `ok: true`, `integrity: record-and-replay`, `decision: allow`, with caller redacted.
- Cite bundle SHA-256: `sha256-b59b113445140ea0c0e62416875ba7be3372f2b79e73e1ab4e8bb7f46d695623`.

The complete machine outputs are in `image/verify.json` and `image/cite.json`; `image/query-demo.json` includes the retrieved rule and receipt ID. Export reported zero findings. In the retrieved rule, a same-domain overlap is a conflict for address allocations (subject to explicit route-versus-allocation context).

The receipt is an integrity check over the retrieved rule and pinned image, not a certification of actual connectivity, approval of a production change, or independent proof of every recommendation.

## Sources and rights

- [RFC 4632, CIDR](https://www.rfc-editor.org/rfc/rfc4632)
- [RFC 3021, IPv4 /31 point-to-point links](https://www.rfc-editor.org/rfc/rfc3021)
- [RFC 5737, documentation IPv4 ranges](https://www.rfc-editor.org/rfc/rfc5737)
- [RFC 3849, documentation IPv6 range](https://www.rfc-editor.org/rfc/rfc3849)
- [RFC 4291, IPv6 addressing architecture](https://www.rfc-editor.org/rfc/rfc4291)
- [Python ipaddress reference](https://docs.python.org/3/library/ipaddress.html)
- Knolo upstream [pack-share-mount](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md) and [portable receipt](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md) guides, used as API references, not reproduced.
- [Challenge #294](https://github.com/HiveForensics-AI/knolo-core/issues/294)

Original content and code, created and tested by an AI coding assistant; the human entrant @avtymkiv authorized this public Apache-2.0 release (see LICENSE). No human code review is claimed. A prize is not guaranteed.
