#!/usr/bin/env python3
"""Read-only health check for the TRG Arista switches over eAPI.

Runs "show" commands only. It changes nothing on the switches.
Password: set TRG_EAPI_PASS in the environment, or type it when asked.
"""
import argparse
import getpass
import json
import os
import pathlib
import sys

import requests
import urllib3
import yaml

CMDS = [
    "show hostname",
    "show version",
    "show mlag",
    "show interfaces status",
    "show interfaces counters rates",
    "show interfaces counters errors",
    "show interfaces transceiver",
    "show port-channel",
    "show lldp neighbors",
    "show system environment temperature",
    "show system environment cooling",
    "show system environment power",
]


def run(session, host, cmd, timeout):
    """Run one command; return (data, error). One command at a time, so an
    unsupported command on one model doesn't hide the others."""
    body = {"jsonrpc": "2.0", "method": "runCmds", "id": "trg",
            "params": {"version": 1, "cmds": [cmd], "format": "json"}}
    try:
        r = session.post(f"https://{host}/command-api", json=body, timeout=timeout)
        r.raise_for_status()
        j = r.json()
    except Exception as e:  # network, TLS, auth, JSON
        return None, str(e)
    if "error" in j:
        return None, j["error"].get("message", str(j["error"]))
    return j["result"][0], None


def check(dev, cfg, pw, args):
    s = requests.Session()
    s.auth = (cfg["username"], pw)
    s.verify = cfg.get("verify_tls", True)
    out, errs, problems = {}, {}, []
    for c in CMDS:
        data, err = run(s, dev["host"], c, cfg.get("timeout", 10))
        if err:
            errs[c] = err
        else:
            out[c] = data
    if not out:
        return out, errs, [f"UNREACHABLE: {next(iter(errs.values()))}"]

    v = out.get("show version", {})
    mem = v.get("memTotal") and 100 * (1 - v.get("memFree", 0) / v["memTotal"])
    info = (f"{v.get('modelName', '?')}  EOS {v.get('version', '?')}  "
            f"uptime {v.get('uptime', 0) / 86400:.1f} d"
            + (f"  memory {mem:.0f}%" if mem else ""))

    m = out.get("show mlag", {})
    if m.get("state") not in (None, "disabled"):
        info += f"\n    MLAG {m.get('state')}, peer {m.get('negStatus')}, peer-link {m.get('peerLinkStatus')}"
        if m.get("state") != "active" or m.get("negStatus") != "connected":
            problems.append(f"MLAG not healthy: state={m.get('state')} neg={m.get('negStatus')}")
        ports = m.get("mlagPorts", {})
        bad = {k: n for k, n in ports.items() if k in ("Inactive", "Active-partial") and n}
        if bad:
            problems.append(f"MLAG ports degraded: {bad}")

    st = out.get("show interfaces status", {}).get("interfaceStatuses", {})
    rates = out.get("show interfaces counters rates", {}).get("interfaces", {})
    for ifn, r in rates.items():
        bw = st.get(ifn, {}).get("bandwidth") or 0
        if bw:
            u = max(r.get("inBpsRate", 0), r.get("outBpsRate", 0)) / bw * 100
            if u >= args.util_warn:
                problems.append(f"{ifn} {u:.0f}% busy")

    errc = out.get("show interfaces counters errors", {}).get("interfaceErrorCounters", {})
    for ifn, e in errc.items():
        if e.get("fcsErrors", 0):
            problems.append(f"{ifn} {e['fcsErrors']} FCS/CRC errors (total since clear)")

    xcvr = out.get("show interfaces transceiver", {}).get("interfaces", {})
    for ifn, x in xcvr.items():
        rx = x.get("rxPower")
        if rx is not None and st.get(ifn, {}).get("linkStatus") == "connected" and rx < args.rx_warn:
            problems.append(f"{ifn} low Rx light {rx:.1f} dBm")

    for c, key, good in (("show system environment temperature", "systemStatus", "temperatureOk"),
                         ("show system environment cooling", "systemStatus", "coolingOk")):
        val = out.get(c, {}).get(key)
        if val and val != good:
            problems.append(f"{c.split()[-1]}: {val}")
    for psu, p in out.get("show system environment power", {}).get("powerSupplies", {}).items():
        if p.get("state") not in (None, "ok"):
            problems.append(f"PSU {psu}: {p.get('state')}")

    for pc, d in out.get("show port-channel", {}).get("portChannels", {}).items():
        if d.get("inactivePorts"):
            problems.append(f"{pc} inactive members: {', '.join(d['inactivePorts'])}")

    if not args.quiet:
        print(f"    {info}")
        nb = out.get("show lldp neighbors", {}).get("lldpNeighbors", [])
        if nb and args.lldp:
            print("    LLDP neighbors (check against the drawing):")
            for n in nb:
                print(f"      {n.get('port', '?'):<16} -> {n.get('neighborDevice', '?')} {n.get('neighborPort', '')}")
    return out, errs, problems


def main():
    ap = argparse.ArgumentParser(description="Read-only eAPI check of the TRG switches")
    ap.add_argument("--devices", default="devices.yaml")
    ap.add_argument("--only", help="check just this switch name")
    ap.add_argument("--util-warn", type=float, default=70, help="warn at this %% busy (default 70)")
    ap.add_argument("--rx-warn", type=float, default=-10, help="warn below this Rx dBm (default -10)")
    ap.add_argument("--lldp", action="store_true", help="print LLDP neighbors")
    ap.add_argument("--quiet", action="store_true", help="print problems only")
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.devices))
    if not cfg.get("verify_tls", True):
        urllib3.disable_warnings()
    pw = os.environ.get("TRG_EAPI_PASS") or getpass.getpass(f"eAPI password for {cfg['username']}: ")
    raw = pathlib.Path("raw")
    raw.mkdir(exist_ok=True)

    total = 0
    for dev in cfg["devices"]:
        if args.only and dev["name"] != args.only:
            continue
        if not dev.get("host") or dev["host"] == "CHANGE-ME":
            print(f"{dev['name']}: skipped, no host set in {args.devices}")
            continue
        if not args.quiet:
            print(f"{dev['name']} ({dev['host']})")
        out, errs, problems = check(dev, cfg, pw, args)
        (raw / f"{dev['name']}.json").write_text(json.dumps({"results": out, "errors": errs}, indent=2))
        for c, e in errs.items():
            if not args.quiet:
                print(f"    command failed: {c}: {e}")
        for p in problems:
            print(f"  ! {dev['name']}: {p}")
        if not problems and not args.quiet:
            print("    OK")
        total += len(problems)
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
