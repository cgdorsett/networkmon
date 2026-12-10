from reportlab.lib.pagesizes import letter
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Preformatted, Table, TableStyle,
                                KeepTogether, PageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
POLLER = HERE.parent / "poller"

INK = colors.HexColor("#15181d"); MUTE = colors.HexColor("#5b6370"); ACC = colors.HexColor("#1f6fe0")
CODEBG = colors.HexColor("#f2f4f7"); WARNBG = colors.HexColor("#fff4e0"); WARN = colors.HexColor("#b26a00")
body = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=14.5, textColor=INK, spaceAfter=5)
small = ParagraphStyle("s", parent=body, fontSize=9.5, leading=13, textColor=MUTE)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=INK, spaceAfter=6)
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=INK, spaceBefore=12, spaceAfter=4, keepWithNext=1)
step = ParagraphStyle("st", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=INK, spaceBefore=10, spaceAfter=3)
bul = ParagraphStyle("bu", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=2)
code = ParagraphStyle("c", fontName="Courier", fontSize=8.6, leading=11, textColor=INK)
code7 = ParagraphStyle("c7", fontName="Courier", fontSize=6.6, leading=8.4, textColor=INK)

def P(t, s=body): return Paragraph(t, s)
def B(items): return [Paragraph(i, bul, bulletText="•") for i in items]
def C(t, s=code, w=492):
    tb = Table([[Preformatted(t.strip("\n"), s)]], colWidths=[w])
    tb.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), CODEBG), ("LEFTPADDING",(0,0),(-1,-1),8),
                            ("RIGHTPADDING",(0,0),(-1,-1),8), ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6)]))
    return tb
def chunks(t, n=68):
    ls=t.rstrip("\n").split("\n"); return ["\n".join(ls[i:i+n]) for i in range(0,len(ls),n)]
def CW(t): return C(t, code, 440)
def NOTE(t):
    tb = Table([[P(t, ParagraphStyle("n", parent=body, fontSize=10, leading=13.5, spaceAfter=0))]], colWidths=[492])
    tb.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),WARNBG), ("LINEBEFORE",(0,0),(0,-1),3,WARN),
                            ("LEFTPADDING",(0,0),(-1,-1),10), ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6)]))
    return tb
def STEP(n, title, *flow): return [KeepTogether([P(f'<font color="#1f6fe0">Step {n}.</font> {title}', step), *flow[:2]]), *flow[2:]]

s = []
s += [P("Testing the Arista monitor on the TRG network", h1),
      P("A step-by-step guide to running a read-only health check against your 10 Arista switches, "
        "before connecting the dashboard to live data. Every step on the switches is read-only for the "
        "monitor except two small config changes (a monitor account and eAPI), and both can be removed "
        "in under a minute.", body), Spacer(1,4),
      NOTE("<b>Start small.</b> Do steps 4 to 9 on TRG-R5-OOBSW1 first. It is the out-of-band switch, so a "
           "mistake there cannot affect production traffic. Only then roll out to the other nine. Follow your "
           "normal change process for the switch config changes.")]

s += [P("What you need", h2)] + B([
  "A machine to run the monitor from. Either a Linux VM (Ubuntu 22.04 or 24.04: 2 vCPU, 4 GB RAM, 20 GB disk), "
  "or your Windows laptop for testing (see Part 1B). It must reach the switch management IPs over TCP 443.",
  "Admin access to each switch to add one account and enable eAPI.",
  "Git, and the project repository: <font face='Courier'>https://github.com/cgdorsett/networkmon</font>. "
  "The health-check script, the switch list template, the dashboard and this guide all come from there.",
  "The management IPs for TRG-R4-xgw1 and TRG-R4-DMZ1, which are not on the drawing."])

s += [P("The switches", h2), P("From your network drawing. Confirm the two blanks and whether the cores are managed on their VLAN 908 IPs.", small)]
rows = [["Switch","Model","Mgmt IP","Role"],
 ["TRG-R5-OOBSW1","7010TX-48C-F","192.0.2.10","Out-of-band (test here first)"],
 ["TRG-R4-xgw1","7050SX3-24YC4C","fill in","ISP edge: CrownCastle, Ezee Fiber"],
 ["TRG-R4-DMZ1","7020DT-24S","fill in","DMZ"],
 ["TRG-R4-Core1","7280SR3-48YC6","198.51.100.2 ?","Core, MLAG peer"],
 ["TRG-R4-Core2","7280SR3-48YC6","198.51.100.3 ?","Core, MLAG peer"],
 ["TRG-R2-LANSW1","7010TX-48C-F","192.0.2.15","Access"],
 ["TRG-R5-LANSW1 / 2","7050SX3-48YC8C-F-P","192.0.2.13 / .14","Access, MLAG pair"],
 ["TRG-R6-LANSW1 / 2","7050CX3-32C8C-F-P","192.0.2.11 / .12","Access, MLAG pair"]]
t = Table(rows, colWidths=[1.55*inch,1.6*inch,1.3*inch,2.38*inch])
t.setStyle(TableStyle([("FONT",(0,0),(-1,0),"Helvetica-Bold",9.5),("FONT",(0,1),(-1,-1),"Helvetica",9.5),
  ("TEXTCOLOR",(0,0),(-1,-1),INK),("LINEBELOW",(0,0),(-1,0),0.8,INK),("LINEBELOW",(0,1),(-1,-1),0.3,colors.HexColor("#dde1e6")),
  ("BOTTOMPADDING",(0,0),(-1,-1),4),("TOPPADDING",(0,0),(-1,-1),4),("LEFTPADDING",(0,0),(-1,-1),3)]))
s += [t]

s += [P("Part 1. Prepare the monitor host", h2)]
s += STEP(1, "Build the monitor VM",
  P("Put it on a network that can reach the switch management IPs, ideally the management or out-of-band "
    "network rather than a user VLAN. Give it a static IP; you will use it in an access list in Step 5."))
s += STEP(2, "Check it can reach the switches",
  P("From the monitor host, check ping and HTTPS to each switch. Port 443 will refuse until eAPI is enabled, "
    "which is expected; what you are checking now is that nothing in between blocks it."),
  C("ping -c 2 192.0.2.10\nnc -zv 192.0.2.10 443"),
  P("If ping fails, sort out routing or firewall rules first. Core1 and Core2 sit behind 198.51.100.x, so "
    "check that path in particular."))
s += STEP(3, "Clone the repository and install the requirements",
  C("sudo apt update && sudo apt install -y git python3-venv\n"
    "git clone https://github.com/cgdorsett/networkmon.git ~/networkmon\n"
    "cd ~/networkmon/poller\n"
    "python3 -m venv venv && . venv/bin/activate\n"
    "pip install -r requirements.txt\n"
    "cp devices.example.yaml devices.yaml"),
  P("Edit <font face='Courier'>devices.yaml</font> and put in your real management IPs, including the two CHANGE-ME "
    "entries. It stays on your machine: git ignores it, so your IPs are never pushed to GitHub. "
    "Run every later command from <font face='Courier'>~/networkmon/poller</font> with the venv active."),
  NOTE("Before each test session, run <font face='Courier'>git pull</font> in <font face='Courier'>~/networkmon</font> "
       "to get the latest script and dashboard. Your devices.yaml is not touched by a pull."))

s += [P("Part 1B. Or use your Windows laptop instead", h2),
      P("For testing, a Windows laptop works in place of the Linux VM; it clones the same repository. Use these in place of Steps 1 to 3, and the "
        "Windows versions of later commands where shown. Run everything in PowerShell.")]
s += STEP("1B", "Install Python and Git",
  C("winget install -e --id Python.Python.3.12 --source winget\nwinget install -e --id Git.Git --source winget"),
  P("Then close and reopen PowerShell, and check with <font face='Courier'>py --version</font> and "
    "<font face='Courier'>git --version</font>. If <font face='Courier'>py</font> already shows Python 3.10 or newer, skip installing it."),
  P("If winget says <i>Failed when searching source</i>, its package list is out of date or blocked by a proxy or "
    "firewall. In PowerShell run as Administrator, try:"),
  C("winget source reset --force\nwinget source update"),
  P("If it still fails, skip winget: install Python from python.org/downloads (tick <i>Add python.exe to PATH</i> on the "
    "first screen) and Git for Windows from git-scm.com with the default options. If those sites are blocked too, use "
    "Python 3.12 from the Microsoft Store or ask IT to install both."))
s += STEP("2B", "Clone the repository and install the requirements",
  C("git clone https://github.com/cgdorsett/networkmon.git $HOME\\networkmon\n"
    "cd $HOME\\networkmon\\poller\n"
    "py -m venv venv\n"
    ".\\venv\\Scripts\\Activate.ps1\n"
    "pip install -r requirements.txt\n"
    "Copy-Item devices.example.yaml devices.yaml"),
  P("Edit devices.yaml with your real management IPs (Notepad is fine); git ignores it. If Activate.ps1 is blocked, run "
    "<font face='Courier'>Set-ExecutionPolicy -Scope CurrentUser RemoteSigned</font> once and try again. Behind a "
    "corporate proxy, add <font face='Courier'>--proxy http://your-proxy:port</font> to the pip command. Run "
    "<font face='Courier'>git pull</font> in <font face='Courier'>$HOME\\networkmon</font> before each test session."))
s += STEP("3B", "Check the laptop can reach the switches",
  C("Test-NetConnection 192.0.2.10 -Port 443"),
  P("This replaces ping and nc. PingSucceeded and TcpTestSucceeded should both be True once eAPI is on (Step 5). "
    "The laptop needs a route to 192.0.2.x and 198.51.100.x, from the management network or over VPN."))
wt = Table([[P("<b>Step</b>",small), P("<b>Windows (PowerShell)</b>",small)],
   [P("5",small), P("In the EAPI-MONITOR access list, permit your laptop's IP. If it changes with DHCP or VPN, permit the "
     "subnet you connect from (for example <font face='Courier'>permit tcp 10.x.x.0/24 any eq https</font>), and tighten it "
     "again when you move to a permanent monitor server.",small)],
   [P("6",small), P("Skip the curl test; sending JSON with curl in PowerShell is awkward. Step 7 checks the same thing.",small)],
   [P("7",small), CW("$env:TRG_EAPI_PASS = '<password>'    # optional; otherwise type it when asked\n"
                    "py trg_eapi_test.py --only TRG-R5-OOBSW1 --lldp\n"
                    "Remove-Item Env:TRG_EAPI_PASS        # when finished")],
   [P("9, 10",small), CW("py trg_eapi_test.py --lldp")],
   [P("11",small), CW("& { for ($i=0; $i -lt 120; $i++) { Get-Date; py trg_eapi_test.py --quiet;\n"
                     "    Start-Sleep 30 } } | Tee-Object soak.log")],
   [P("12",small), CW("py trg_eapi_test.py --util-warn 1\npy trg_eapi_test.py --rx-warn 0")]],
   colWidths=[46, 446])
wt.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LINEBELOW",(0,0),(-1,-1),0.3,colors.HexColor("#dde1e6")),
   ("LEFTPADDING",(0,0),(-1,-1),3),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
s += [KeepTogether([P("Windows versions of the later commands", step), wt]), Spacer(1,6), NOTE("Turn off sleep on the laptop for the one-hour test in Step 11, or the loop stops when the "
      "laptop sleeps. Results are saved in a <font face='Courier'>raw</font> folder inside "
      "<font face='Courier'>networkmon\\poller</font>.")]

s += [P("Part 2. Prepare one switch: TRG-R5-OOBSW1", h2)]
s += STEP(4, "Create a read-only monitor account",
  C("configure\nusername monitor privilege 1 role network-operator secret <strong-password>\nend\nwrite memory"),
  P("network-operator is the built-in read-only role in EOS. Roles are only enforced when command "
    "authorization is on (<font face='Courier'>aaa authorization commands all default local</font>), so check "
    "how your switches do AAA. If you use TACACS+ or RADIUS, create the account there with a read-only "
    "profile instead, and skip the local username."),
  NOTE("Never give the monitor account privilege 15 or an admin role. It only needs to run show commands."))
s += STEP(5, "Enable eAPI over HTTPS, limited to the monitor host",
  C("configure\nip access-list EAPI-MONITOR\n   10 permit tcp host <monitor-host-ip> any eq https\n"
    "management api http-commands\n   protocol https\n   no shutdown\n"
    "   ! only if management runs in a VRF, e.g. MGMT:\n   vrf MGMT\n      no shutdown\n"
    "      ip access-group EAPI-MONITOR\nend\nwrite memory"),
  P("If anything else already uses eAPI on these switches (for example automation or CloudVision tasks), add its "
    "source to the access list before applying it. Check the exact syntax against your EOS version; the access-group "
    "line sits under the VRF you serve eAPI from. Then confirm:"),
  C("show management api http-commands"),
  P("You want to see it enabled, HTTPS on port 443, and the right VRF."))
s += STEP(6, "Test one call by hand",
  P("From the monitor host. Typing the password into the prompt keeps it out of your shell history:"),
  C("curl -sk -u monitor https://192.0.2.10/command-api \\\n"
    "  -d '{\"jsonrpc\":\"2.0\",\"method\":\"runCmds\",\"id\":1,\n"
    "       \"params\":{\"version\":1,\"cmds\":[\"show version\"],\"format\":\"json\"}}'"),
  P("You should get JSON back with modelName and version. A 401 means the username or password is wrong; a "
    "timeout means the access list, VRF or a firewall is blocking it."))

s += [P("Part 3. Run the health check", h2)]
s += STEP(7, "Run it against the test switch",
  C("export TRG_EAPI_PASS='<password>'   # or leave unset and type it when asked\n"
    "python3 trg_eapi_test.py --only TRG-R5-OOBSW1 --lldp"),
  P("It prints the model, EOS version, uptime and memory, then any problems found: links over 70% busy, CRC "
    "errors, low optic receive light, MLAG trouble, port-channel members down, fan, temperature or power faults. "
    "The full raw output is saved in the <font face='Courier'>raw/</font> folder so you can see every field."),
  P("A line saying <i>command failed</i> usually means that command is not allowed for the account or not "
    "supported on that model. The rest of the checks still run."))
s += STEP(8, "Check the results against the switch",
  P("Log into the switch and compare a few numbers by hand: <font face='Courier'>show interfaces counters rates</font>, "
    "<font face='Courier'>show interfaces counters errors</font> and <font face='Courier'>show mlag</font>. They should "
    "match what the script reported. Note that CRC counts are totals since the counters were last cleared; the "
    "real poller will report new errors per poll."))
s += STEP(9, "Roll out to the other nine switches",
  P("Repeat Steps 4 and 5 on each switch. A sensible order: the access switches, then DMZ1, then xgw1, and "
    "the two cores last, one at a time. Then run the whole list:"),
  C("python3 trg_eapi_test.py --lldp"))
s += STEP(10, "Confirm the cabling matches the drawing",
  P("The --lldp output lists every neighbor each switch sees. Use it to fill in the ports I could not read or "
    "had to guess from the drawing:"),
  *B(["Core1 and Core2 ports for ae3 to the Cisco VPN firewall (the dashboard assumes Ethernet3 and Ethernet2).",
      "The DMZ1 port facing the Palo Alto edgefw1.",
      "The MLAG peer-link ports on Core1/Core2, R5 and R6.",
      "Kemp Eth1, which the drawing shows heading toward the core."]),
  P("Firewalls usually do not send LLDP unless it is turned on, so some of those may need checking on the firewall side."))

s += [P("Part 4. Soak test and alerts", h2)]
s += STEP(11, "Run it every 30 seconds for an hour",
  C("for i in $(seq 120); do date; python3 trg_eapi_test.py --quiet; sleep 30; done | tee soak.log"),
  P("During the hour, watch CPU on the cores with <font face='Courier'>show processes top once</font>. A dozen "
    "show commands every 30 seconds should be negligible; if you see a noticeable rise, poll less often."))
s += STEP(12, "Test alerts without touching production links",
  P("Do not shut ports or pull cables to test alerts. Lower a threshold instead, so a healthy link trips it:"),
  C("python3 trg_eapi_test.py --util-warn 1      # any link over 1% busy is flagged\n"
    "python3 trg_eapi_test.py --rx-warn 0         # any optic below 0 dBm is flagged"),
  P("The script exits with code 1 when it finds a problem, so it can drive email or a ticket later. If you want "
    "a real link-down test, use an unused port on OOBSW1 with a patch cable."))

s += [P("What comes next", h2)] + B([
  "The concept dashboard is in the repository at <font face='Courier'>dashboard/trg-network-health.html</font>; open it in "
  "a browser. It still shows simulated data.",
  "If the repository is made private, git will ask you to sign in to GitHub when you clone or pull: Windows opens a "
  "browser sign-in; on Linux use a personal access token or an SSH key.",
  "Turn the test script into the poller: same commands, run every 30 seconds, results written to SQLite.",
  "Add a small Flask API that serves the latest results, and point the dashboard at it instead of the simulated data.",
  "Add email alerts that fire once when a problem starts and once when it clears, not on every poll.",
  "Replace <font face='Courier'>verify_tls: false</font> with trusted certificates on the switches."])

s += [P("Rolling back", h2), P("To remove everything from a switch:"),
      C("configure\nno username monitor\nmanagement api http-commands\n   shutdown        ! only if nothing else uses eAPI\n"
        "no ip access-list EAPI-MONITOR\nend\nwrite memory")]

s += [PageBreak(), P("Appendix A. devices.example.yaml (copy to devices.yaml)", h2), C((POLLER / "devices.example.yaml").read_text(), code7),
      P("Appendix B. trg_eapi_test.py", h2),
      P("Read-only: it only sends show commands. Tested against sample switch output, not yet against your switches.", small),
      *[C(ch, code7) for ch in chunks((POLLER / "trg_eapi_test.py").read_text())]]

def foot(c, d):
    c.saveState(); c.setFont("Helvetica", 8.5); c.setFillColor(MUTE)
    c.drawString(0.75*inch, 0.5*inch, "TRG Arista monitor: getting started with testing")
    c.drawRightString(7.75*inch, 0.5*inch, f"Page {d.page}"); c.restoreState()

doc = SimpleDocTemplate(str(HERE / "TRG Arista Monitor Testing Guide.pdf"), pagesize=letter, leftMargin=0.75*inch, rightMargin=0.75*inch,
                        topMargin=0.7*inch, bottomMargin=0.75*inch, title="TRG Arista Monitor Testing Guide", author="Claude")
doc.build(s, onFirstPage=foot, onLaterPages=foot)
