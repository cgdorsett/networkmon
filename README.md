# networkmon

A free, home-built monitor for an Arista network: a read-only eAPI health check today, and a live dashboard to come.

The network it is built around has 10 Arista switches: an ISP edge switch (two ISP circuits), a DMZ switch, an MLAG core pair, five access switches in three MLAG groups, and an out-of-band switch. Firewalls, the SD-WAN box and the load balancer are watched from the Arista ports facing them.

> IP addresses in this repository are placeholders from documentation ranges (192.0.2.x, 198.51.100.x). Keep your real switch list in `poller/devices.yaml`, which git ignores.

## What's here

| Path | What it is |
|---|---|
| `dashboard/trg-network-health.html` | Concept dashboard with **simulated data**: health cards, a draggable uplink map, alerts, bandwidth chart and link table. Open it in a browser. |
| `poller/trg_eapi_test.py` | Read-only health check. Sends only `show` commands over eAPI and reports busy links, CRC errors, low optic light, MLAG, port-channel, fan, temperature and power problems. |
| `poller/devices.example.yaml` | Switch list template. Copy to `devices.yaml` and fill in real IPs. |
| `docs/TRG Arista Monitor Testing Guide.pdf` | Step-by-step guide: switch prep, running the check on Linux or Windows, soak test, alert testing, rollback. |
| `docs/build_guide.py` | Rebuilds the PDF (`pip install reportlab`, then `python docs/build_guide.py`). |

## Quick start

On each switch (start with the out-of-band switch), add a read-only account and enable eAPI over HTTPS. See Part 2 of the guide.

**Linux**
```bash
cd poller
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt
cp devices.example.yaml devices.yaml   # then edit the IPs
python3 trg_eapi_test.py --only TRG-R5-OOBSW1 --lldp
```

**Windows (PowerShell)**
```powershell
cd poller
py -m venv venv; .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item devices.example.yaml devices.yaml   # then edit the IPs
py trg_eapi_test.py --only TRG-R5-OOBSW1 --lldp
```

The script asks for the password, or reads it from `TRG_EAPI_PASS`. It exits with code 1 when it finds a problem. Raw switch output is saved in `raw/`.

## Status

- [x] Concept dashboard (simulated data)
- [x] Read-only eAPI health check
- [ ] Poller every 30 s into SQLite
- [ ] Flask API feeding the dashboard live data
- [ ] Email alerts on problem start and clear
- [ ] Trusted TLS certificates (`verify_tls: true`)
