---
name: cidr-change-review
description: Offline rules for reviewing planned address ranges before changing network configuration.
---

# CIDR change review

Use this checklist on a proposed address plan supplied for review. It never discovers, scans, modifies, or connects to a network. Inputs must be explicit CIDR prefixes; an absent routing domain is a blocking data-quality error. Review findings first, then let a human approve any actual change.

## CIDR overlap review (rule C01)
Normalize an explicit IP network to its first address before comparing, but do not silently accept host bits: a CIDR such as 192.0.2.42/26 is non-canonical and should be corrected or confirmed by its owner. Compare IPv4 with IPv4 and IPv6 with IPv6 only. Within a single routing domain, intersecting proposed allocations are a conflict unless an owner establishes separately that the nested prefix is intentional and is a route rather than an allocation. Adjacent prefixes do not overlap. Identical allocations are duplicates. Across routing domains, overlapping ranges are a review note, not proof of a conflict; verify the actual isolation. An equal prefix is a duplicate even if presented using different valid IPv6 spellings. Never infer an owner's permission merely from a routing domain label.

## CIDR capacity review (rule C02)
An IPv4 prefix of length p contains 2^(32-p) addresses; IPv6 contains 2^(128-p). Total addresses do not equal usable DHCP leases or policy-approved hosts. IPv4 /31 is often used for point-to-point links, and /32 identifies one address. IPv6 /128 identifies one address; do not subtract an IPv4-style network/broadcast pair. Check link type and reservations separately.

## CIDR evidence review (rule C03)
Record the original prefix, canonical prefix, routing domain, finding and rule ID. Verify against a deterministic parser and compare the actual intervals, not string prefixes. If a Knolo query provides the applicable rule, retain its portable receipt and pin. Verification establishes that the cited rule was retrieved with integrity from that image; it does not certify that a real network is safe or that an actual change has been approved.
