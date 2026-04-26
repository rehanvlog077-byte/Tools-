#!/usr/bin/env python3
# ============================================================
#          N E T S C A N P R O  - Network Scanner Tool
#          Developer: T-REX - DEV 
#          Telegram : @NetScanPro
# ============================================================

import socket
import os
import sys
import subprocess
import json
import urllib.request
import urllib.error
import threading
import time
from datetime import datetime

# ─── ANSI Colors ────────────────────────────────────────────
R  = "\033[91m"   # Red
G  = "\033[92m"   # Green
Y  = "\033[93m"   # Yellow
C  = "\033[96m"   # Cyan
M  = "\033[95m"   # Magenta
B  = "\033[94m"   # Blue
W  = "\033[97m"   # White
RESET = "\033[0m"
BOLD  = "\033[1m"

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    clear()
    print(f"""
{C}{BOLD}
 ███╗   ██╗███████╗████████╗███████╗ ██████╗ █████╗ ███╗   ██╗
 ████╗  ██║██╔════╝╚══██╔══╝██╔════╝██╔════╝██╔══██╗████╗  ██║
 ██╔██╗ ██║█████╗     ██║   ███████╗██║     ███████║██╔██╗ ██║
 ██║╚██╗██║██╔══╝     ██║   ╚════██║██║     ██╔══██║██║╚██╗██║
 ██║ ╚████║███████╗   ██║   ███████║╚██████╗██║  ██║██║ ╚████║
 ╚═╝  ╚═══╝╚══════╝   ╚═╝   ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝
{RESET}{M}  ███████╗ ██████╗ █████╗ ███╗   ██╗██████╗ ██████╗  ██████╗
{M}  ██╔════╝██╔════╝██╔══██╗████╗  ██║██╔══██╗██╔══██╗██╔═══██╗
{M}  ███████╗██║     ███████║██╔██╗ ██║██████╔╝██████╔╝██║   ██║
{M}  ╚════██║██║     ██╔══██║██║╚██╗██║██╔═══╝ ██╔══██╗██║   ██║
{M}  ███████║╚██████╗██║  ██║██║ ╚████║██║     ██║  ██║╚██████╔╝
{M}  ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝     ╚═╝  ╚═╝ ╚═════╝
{RESET}
{Y}         Developer : T-Rex. DEV{RESET}
{C}         Telegram  : @Trexoop{RESET}
{G}         Version   : 1.0  |  Python Network Tool{RESET}
""")

def menu():
    banner()
    print(f"  {C}[{W}1{C}]{G}   HOST SCANNER")
    print(f"  {C}[{W}2{C}]{G}   SUBDOMAIN FINDER")
    print(f"  {C}[{W}3{C}]{G}   IP LOOKUP")
    print(f"  {C}[{W}4{C}]{Y}   FILE TOOLKIT")
    print(f"  {C}[{W}5{C}]{Y}   PORT SCANNER")
    print(f"  {C}[{W}6{C}]{C}   DNS RECORD")
    print(f"  {C}[{W}7{C}]{C}   HOST INFO")
    print(f"  {C}[{W}8{C}]{M}   HELP")
    print(f"  {C}[{W}9{C}]{B}   UPDATE (Check)")
    print(f"  {C}[{W}0{C}]{R}   EXIT")
    print(f"\n  {W}[-]  {C}Your Choice: {RESET}", end="")

# ──────────────────────────────────────────────────────────────
# 1. HOST SCANNER  –  ping sweep on a /24 subnet
# ──────────────────────────────────────────────────────────────
def host_scanner():
    banner()
    print(f"{C}[*] HOST SCANNER{RESET}\n")
    target = input(f"{Y}[?] Enter IP or subnet (e.g. 192.168.1 or 192.168.1.1): {RESET}").strip()
    if not target:
        print(f"{R}[!] No input given.{RESET}")
        input(f"\n{Y}[Press Enter to go back]{RESET}")
        return

    # If full IP given, just ping once
    if target.count(".") == 3:
        hosts = [target]
    else:
        # treat as prefix, sweep 1-254
        prefix = target.rstrip(".")
        hosts = [f"{prefix}.{i}" for i in range(1, 255)]

    print(f"{G}[*] Scanning {len(hosts)} host(s)…{RESET}\n")
    alive = []
    lock = threading.Lock()

    def ping(ip):
        param = "-n" if os.name == "nt" else "-c"
        cmd = ["ping", param, "1", "-W", "1", ip]
        try:
            result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if result.returncode == 0:
                with lock:
                    alive.append(ip)
                    print(f"  {G}[UP]  {ip}{RESET}")
        except Exception:
            pass

    threads = []
    for ip in hosts:
        t = threading.Thread(target=ping, args=(ip,))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()

    print(f"\n{C}[*] Scan complete. {G}{len(alive)}{C} host(s) alive.{RESET}")
    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 2. SUBDOMAIN FINDER  –  wordlist bruteforce via DNS
# ──────────────────────────────────────────────────────────────
def subdomain_finder():
    banner()
    print(f"{C}[*] SUBDOMAIN FINDER{RESET}\n")
    domain = input(f"{Y}[?] Enter domain (e.g. example.com): {RESET}").strip()
    if not domain:
        print(f"{R}[!] No domain entered.{RESET}")
        input(f"\n{Y}[Press Enter to go back]{RESET}")
        return

    wordlist = [
        "www","mail","ftp","smtp","pop","ns1","ns2","vpn","remote",
        "dev","staging","api","admin","portal","cdn","shop","blog",
        "test","beta","cloud","m","app","forum","news","login",
        "dashboard","git","jira","jenkins","ci","static","assets"
    ]

    print(f"{G}[*] Checking {len(wordlist)} subdomains…{RESET}\n")
    found = []

    def check(sub):
        hostname = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(hostname)
            found.append((hostname, ip))
            print(f"  {G}[FOUND] {hostname:40s} → {ip}{RESET}")
        except socket.gaierror:
            pass

    threads = [threading.Thread(target=check, args=(s,)) for s in wordlist]
    for t in threads: t.start()
    for t in threads: t.join()

    print(f"\n{C}[*] Done. {G}{len(found)}{C} subdomain(s) found.{RESET}")
    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 3. IP LOOKUP  –  geolocation via ip-api.com (free, no key)
# ──────────────────────────────────────────────────────────────
def ip_lookup():
    banner()
    print(f"{C}[*] IP LOOKUP{RESET}\n")
    ip = input(f"{Y}[?] Enter IP address (leave blank for your own): {RESET}").strip()
    target = ip if ip else ""
    url = f"http://ip-api.com/json/{target}"
    print(f"{G}[*] Fetching info…{RESET}\n")
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        if data.get("status") == "fail":
            print(f"{R}[!] Lookup failed: {data.get('message', 'unknown error')}{RESET}")
        else:
            fields = [
                ("IP",          data.get("query","-")),
                ("Country",     data.get("country","-")),
                ("Region",      data.get("regionName","-")),
                ("City",        data.get("city","-")),
                ("ZIP",         data.get("zip","-")),
                ("Latitude",    str(data.get("lat","-"))),
                ("Longitude",   str(data.get("lon","-"))),
                ("Timezone",    data.get("timezone","-")),
                ("ISP",         data.get("isp","-")),
                ("Org",         data.get("org","-")),
                ("AS",          data.get("as","-")),
            ]
            for k, v in fields:
                print(f"  {C}{k:<12}{RESET}: {W}{v}{RESET}")
    except Exception as e:
        print(f"{R}[!] Error: {e}{RESET}")
    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 4. FILE TOOLKIT  –  list / read / delete / rename / info
# ──────────────────────────────────────────────────────────────
def file_toolkit():
    while True:
        banner()
        print(f"{C}[*] FILE TOOLKIT{RESET}\n")
        print(f"  {C}[1]{G} List files in directory")
        print(f"  {C}[2]{G} Read a text file")
        print(f"  {C}[3]{Y} Delete a file")
        print(f"  {C}[4]{Y} Rename a file")
        print(f"  {C}[5]{M} File info (size, dates)")
        print(f"  {C}[0]{R} Back to main menu")
        ch = input(f"\n  {W}[-] Choice: {RESET}").strip()

        if ch == "1":
            path = input(f"{Y}[?] Directory path (Enter = current): {RESET}").strip() or "."
            try:
                items = os.listdir(path)
                print(f"\n{G}Contents of {path}:{RESET}")
                for item in sorted(items):
                    full = os.path.join(path, item)
                    tag = f"{C}[DIR]{RESET} " if os.path.isdir(full) else f"{W}[FILE]{RESET}"
                    print(f"  {tag} {item}")
                print(f"\n{C}Total: {len(items)} item(s){RESET}")
            except Exception as e:
                print(f"{R}[!] Error: {e}{RESET}")
            input(f"\n{Y}[Press Enter]{RESET}")

        elif ch == "2":
            fp = input(f"{Y}[?] File path: {RESET}").strip()
            try:
                with open(fp, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                print(f"\n{G}─── Content of {fp} ───{RESET}\n{W}{content}{RESET}")
            except Exception as e:
                print(f"{R}[!] Error: {e}{RESET}")
            input(f"\n{Y}[Press Enter]{RESET}")

        elif ch == "3":
            fp = input(f"{Y}[?] File path to delete: {RESET}").strip()
            confirm = input(f"{R}[!] Are you sure? (yes/no): {RESET}").strip().lower()
            if confirm == "yes":
                try:
                    os.remove(fp)
                    print(f"{G}[✓] Deleted: {fp}{RESET}")
                except Exception as e:
                    print(f"{R}[!] Error: {e}{RESET}")
            else:
                print(f"{Y}[*] Cancelled.{RESET}")
            input(f"\n{Y}[Press Enter]{RESET}")

        elif ch == "4":
            src = input(f"{Y}[?] Current filename: {RESET}").strip()
            dst = input(f"{Y}[?] New filename    : {RESET}").strip()
            try:
                os.rename(src, dst)
                print(f"{G}[✓] Renamed to: {dst}{RESET}")
            except Exception as e:
                print(f"{R}[!] Error: {e}{RESET}")
            input(f"\n{Y}[Press Enter]{RESET}")

        elif ch == "5":
            fp = input(f"{Y}[?] File path: {RESET}").strip()
            try:
                st = os.stat(fp)
                size = st.st_size
                created  = datetime.fromtimestamp(st.st_ctime).strftime("%Y-%m-%d %H:%M:%S")
                modified = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                print(f"\n  {C}File   {RESET}: {W}{fp}{RESET}")
                print(f"  {C}Size   {RESET}: {W}{size} bytes ({size/1024:.2f} KB){RESET}")
                print(f"  {C}Created{RESET}: {W}{created}{RESET}")
                print(f"  {C}Modified{RESET}: {W}{modified}{RESET}")
            except Exception as e:
                print(f"{R}[!] Error: {e}{RESET}")
            input(f"\n{Y}[Press Enter]{RESET}")

        elif ch == "0":
            break

# ──────────────────────────────────────────────────────────────
# 5. PORT SCANNER  –  TCP connect scan with threading
# ──────────────────────────────────────────────────────────────
def port_scanner():
    banner()
    print(f"{C}[*] PORT SCANNER{RESET}\n")
    host = input(f"{Y}[?] Target host/IP: {RESET}").strip()
    if not host:
        print(f"{R}[!] No target given.{RESET}")
        input(f"\n{Y}[Press Enter to go back]{RESET}")
        return
    range_input = input(f"{Y}[?] Port range (e.g. 1-1024 or leave blank for 1-1024): {RESET}").strip()
    try:
        if "-" in range_input:
            start, end = map(int, range_input.split("-"))
        elif range_input.isdigit():
            start = end = int(range_input)
        else:
            start, end = 1, 1024
    except ValueError:
        start, end = 1, 1024

    print(f"\n{G}[*] Scanning {host} ports {start}-{end}…{RESET}\n")
    open_ports = []
    lock = threading.Lock()
    semaphore = threading.Semaphore(200)   # max 200 concurrent threads

    # Common service names
    services = {
        21:"FTP", 22:"SSH", 23:"Telnet", 25:"SMTP", 53:"DNS",
        80:"HTTP", 110:"POP3", 143:"IMAP", 443:"HTTPS", 445:"SMB",
        3306:"MySQL", 3389:"RDP", 5432:"PostgreSQL", 6379:"Redis",
        8080:"HTTP-Alt", 8443:"HTTPS-Alt", 27017:"MongoDB"
    }

    def scan(port):
        with semaphore:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex((host, port))
                sock.close()
                if result == 0:
                    svc = services.get(port, "unknown")
                    with lock:
                        open_ports.append(port)
                        print(f"  {G}[OPEN] {port:<6} {svc}{RESET}")
            except Exception:
                pass

    threads = []
    for p in range(start, end + 1):
        t = threading.Thread(target=scan, args=(p,))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()

    print(f"\n{C}[*] Scan complete. {G}{len(open_ports)}{C} open port(s).{RESET}")
    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 6. DNS RECORD  –  A, AAAA, MX, NS, TXT via nslookup / socket
# ──────────────────────────────────────────────────────────────
def dns_record():
    banner()
    print(f"{C}[*] DNS RECORD{RESET}\n")
    domain = input(f"{Y}[?] Enter domain: {RESET}").strip()
    if not domain:
        print(f"{R}[!] No domain entered.{RESET}")
        input(f"\n{Y}[Press Enter to go back]{RESET}")
        return

    print(f"\n{G}[*] Resolving records for: {domain}{RESET}\n")

    # A record via socket
    try:
        ip = socket.gethostbyname(domain)
        print(f"  {C}A Record   {RESET}: {W}{ip}{RESET}")
    except Exception as e:
        print(f"  {C}A Record   {RESET}: {R}Error – {e}{RESET}")

    # All IPs (AAAA + A) via getaddrinfo
    try:
        results = socket.getaddrinfo(domain, None)
        ips = list({r[4][0] for r in results})
        for ip in ips:
            kind = "AAAA" if ":" in ip else "A   "
            print(f"  {C}{kind} Record  {RESET}: {W}{ip}{RESET}")
    except Exception:
        pass

    # nslookup for MX / NS / TXT
    for rtype in ["MX", "NS", "TXT"]:
        try:
            if os.name == "nt":
                cmd = ["nslookup", f"-type={rtype}", domain]
            else:
                cmd = ["dig", "+short", rtype, domain]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            output = result.stdout.strip()
            if output:
                print(f"\n  {C}{rtype} Records:{RESET}")
                for line in output.splitlines():
                    if line.strip():
                        print(f"    {W}{line.strip()}{RESET}")
        except FileNotFoundError:
            print(f"  {Y}[*] '{cmd[0]}' not found – skipping {rtype}{RESET}")
        except Exception as e:
            print(f"  {R}[!] {rtype} error: {e}{RESET}")

    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 7. HOST INFO  –  reverse DNS, WHOIS snippet, open ports
# ──────────────────────────────────────────────────────────────
def host_info():
    banner()
    print(f"{C}[*] HOST INFO{RESET}\n")
    target = input(f"{Y}[?] Enter hostname or IP: {RESET}").strip()
    if not target:
        print(f"{R}[!] No input given.{RESET}")
        input(f"\n{Y}[Press Enter to go back]{RESET}")
        return

    # Resolve IP
    try:
        ip = socket.gethostbyname(target)
        print(f"  {C}Resolved IP  {RESET}: {W}{ip}{RESET}")
    except Exception as e:
        print(f"  {R}[!] Cannot resolve: {e}{RESET}")
        input(f"\n{Y}[Press Enter to go back]{RESET}")
        return

    # Reverse DNS
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        print(f"  {C}Reverse DNS  {RESET}: {W}{hostname}{RESET}")
    except Exception:
        print(f"  {C}Reverse DNS  {RESET}: {Y}N/A{RESET}")

    # OS guess via TTL (ping)
    try:
        param = "-n" if os.name == "nt" else "-c"
        res = subprocess.run(["ping", param, "1", ip], capture_output=True, text=True, timeout=5)
        output = res.stdout
        if "ttl=64" in output.lower() or "ttl=63" in output.lower():
            os_guess = "Linux/Unix"
        elif "ttl=128" in output.lower() or "ttl=127" in output.lower():
            os_guess = "Windows"
        elif "ttl=254" in output.lower():
            os_guess = "Cisco/Network Device"
        else:
            os_guess = "Unknown"
        print(f"  {C}OS Guess     {RESET}: {W}{os_guess}{RESET}")
    except Exception:
        print(f"  {C}OS Guess     {RESET}: {Y}N/A{RESET}")

    # GeoIP via ip-api
    try:
        url = f"http://ip-api.com/json/{ip}?fields=country,regionName,city,isp,org"
        with urllib.request.urlopen(url, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        print(f"  {C}Country      {RESET}: {W}{data.get('country','-')}{RESET}")
        print(f"  {C}Region       {RESET}: {W}{data.get('regionName','-')}{RESET}")
        print(f"  {C}City         {RESET}: {W}{data.get('city','-')}{RESET}")
        print(f"  {C}ISP          {RESET}: {W}{data.get('isp','-')}{RESET}")
        print(f"  {C}Org          {RESET}: {W}{data.get('org','-')}{RESET}")
    except Exception:
        print(f"  {Y}[*] GeoIP unavailable (no internet?){RESET}")

    # Quick scan top 15 ports
    print(f"\n{G}[*] Quick-scanning top ports…{RESET}")
    top_ports = [21,22,23,25,53,80,110,143,443,445,3306,3389,5432,8080,8443]
    open_ports = []
    for port in top_ports:
        try:
            s = socket.socket()
            s.settimeout(0.5)
            if s.connect_ex((ip, port)) == 0:
                open_ports.append(port)
            s.close()
        except Exception:
            pass
    if open_ports:
        print(f"  {G}Open ports: {', '.join(map(str, open_ports))}{RESET}")
    else:
        print(f"  {Y}No common ports open.{RESET}")

    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 8. HELP
# ──────────────────────────────────────────────────────────────
def show_help():
    banner()
    print(f"{C}{'─'*55}{RESET}")
    print(f"{W}  NetScanPro – Help & Usage Guide{RESET}")
    print(f"{C}{'─'*55}{RESET}\n")
    helps = [
        ("1. HOST SCANNER",    "Ping sweep a subnet or single host to find\n"
                               "               live machines on the network."),
        ("2. SUBDOMAIN FINDER","Brute-force subdomains of a domain using a\n"
                               "               built-in wordlist via DNS resolution."),
        ("3. IP LOOKUP",       "Get geolocation, ISP, timezone and org info\n"
                               "               for any IP address (uses ip-api.com)."),
        ("4. FILE TOOLKIT",    "List, read, rename, delete files and get\n"
                               "               detailed file info on your system."),
        ("5. PORT SCANNER",    "TCP connect scan a host across a port range.\n"
                               "               Shows open ports with service names."),
        ("6. DNS RECORD",      "Resolve A, AAAA, MX, NS, TXT DNS records\n"
                               "               for any domain."),
        ("7. HOST INFO",       "Full recon: IP, reverse DNS, OS guess, GeoIP,\n"
                               "               and quick open port scan."),
        ("9. UPDATE",          "Check if a newer version is available on GitHub."),
        ("0. EXIT",            "Quit the program."),
    ]
    for title, desc in helps:
        print(f"  {G}{title:<22}{RESET}{W}{desc}{RESET}\n")
    print(f"{C}{'─'*55}{RESET}")
    print(f"\n{Y}  For educational and authorized use only.{RESET}")
    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# 9. UPDATE CHECK
# ──────────────────────────────────────────────────────────────
CURRENT_VERSION = "1.0"

def check_update():
    banner()
    print(f"{C}[*] UPDATE CHECK{RESET}\n")
    print(f"{G}[*] Current version: {CURRENT_VERSION}{RESET}")
    print(f"{Y}[*] Checking online…{RESET}\n")
    # Simulate update check (replace URL with your real GitHub raw version file)
    try:
        url = "https://raw.githubusercontent.com/yourname/NetScanPro/main/version.txt"
        with urllib.request.urlopen(url, timeout=6) as resp:
            latest = resp.read().decode().strip()
        if latest == CURRENT_VERSION:
            print(f"{G}[✓] You are up to date! ({CURRENT_VERSION}){RESET}")
        else:
            print(f"{Y}[!] New version available: {latest}{RESET}")
            print(f"{C}    Download: https://github.com/yourname/NetScanPro{RESET}")
    except Exception:
        print(f"{Y}[!] Could not reach update server.{RESET}")
        print(f"{W}    Check manually: https://t.me/NetScanPro{RESET}")
    input(f"\n{Y}[Press Enter to go back]{RESET}")

# ──────────────────────────────────────────────────────────────
# MAIN LOOP
# ──────────────────────────────────────────────────────────────
def main():
    while True:
        menu()
        choice = input().strip()
        if choice == "1":
            host_scanner()
        elif choice == "2":
            subdomain_finder()
        elif choice == "3":
            ip_lookup()
        elif choice == "4":
            file_toolkit()
        elif choice == "5":
            port_scanner()
        elif choice == "6":
            dns_record()
        elif choice == "7":
            host_info()
        elif choice == "8":
            show_help()
        elif choice == "9":
            check_update()
        elif choice == "0":
            banner()
            print(f"\n{R}  Exiting NetScanPro… Goodbye!{RESET}\n")
            sys.exit(0)
        else:
            print(f"\n{R}  [!] Invalid choice. Try again.{RESET}")
            time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{R}[!] Interrupted by user. Exiting…{RESET}\n")
        sys.exit(0)
