<p align="center"><img src="assets/rexui-logo.png" alt="ReXUI" width="520"></p>

<h1 align="center">ReXUI</h1>

<p align="center"><b>One panel for SSH, V2Ray, OpenVPN, UDP Custom, WireGuard and DNS tunnels.<br>One-file installer · everything on port 443 and 80.</b></p>

<p align="center">
<a href="https://github.com/chaliraza777/ReXUI/releases/latest"><img src="https://img.shields.io/github/v/release/chaliraza777/ReXUI?style=for-the-badge&label=version&color=1677ff" alt="latest version"></a> <a href="#-license"><img src="https://img.shields.io/badge/license-GPL--3.0-16a34a?style=for-the-badge" alt="license GPL-3.0"></a> <img src="https://img.shields.io/badge/updates-signed-7c3aed?style=for-the-badge&logo=letsencrypt&logoColor=white" alt="updates signed"> <img src="https://img.shields.io/badge/languages-5-f59e0b?style=for-the-badge&logo=googletranslate&logoColor=white" alt="languages 5">
</p>

<p align="center">
  <a href="#-install"><b>⚡ Install</b></a> &nbsp;·&nbsp; <a href="#-protocols"><b>🔌 Protocols</b></a> &nbsp;·&nbsp; <a href="#-features"><b>✨ Features</b></a> &nbsp;·&nbsp; <a href="#-screenshots"><b>📸 Screenshots</b></a> &nbsp;·&nbsp; <a href="#-security"><b>🔒 Security</b></a> &nbsp;·&nbsp; <a href="#-whats-new"><b>🆕 What's new</b></a> &nbsp;·&nbsp; <a href="#-rex-family"><b>🧩 ReX family</b></a>
</p>

<p align="center"><b>🌐 English · فارسی · Русский · 中文 · العربية</b></p>


<p align="center">
<a href="https://github.com/chaliraza777/ReXUI"><img src="https://img.shields.io/badge/ReXUI%20Panel-server%20panel-16a34a?style=for-the-badge&logo=linux&logoColor=white" alt="ReXUI Panel"></a>
<a href="https://github.com/chaliraza777/ReXUI-App"><img src="https://img.shields.io/badge/ReXUI%20App-manage%20panels-1677ff?style=for-the-badge&logo=android&logoColor=white" alt="ReXUI App"></a>
<a href="https://github.com/chaliraza777/ReXVPN"><img src="https://img.shields.io/badge/ReX%20VPN-Android%20VPN%20app-0284c7?style=for-the-badge&logo=android&logoColor=white" alt="ReX VPN"></a>
</p>

---

## 💻 Supported servers

<p align="center">
<img src="https://img.shields.io/badge/Ubuntu%2022.04-E95420?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu 22.04"> <img src="https://img.shields.io/badge/Ubuntu%2024.04-E95420?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu 24.04"> <img src="https://img.shields.io/badge/Debian%2012-A81D33?style=for-the-badge&logo=debian&logoColor=white" alt="Debian 12"> <img src="https://img.shields.io/badge/Debian%2013-A81D33?style=for-the-badge&logo=debian&logoColor=white" alt="Debian 13">
<br>
<img src="https://img.shields.io/badge/x86__64-0f766e?style=for-the-badge&logo=intel&logoColor=white" alt="x86_64"> <img src="https://img.shields.io/badge/arm64-0f766e?style=for-the-badge&logo=arm&logoColor=white" alt="arm64"> <img src="https://img.shields.io/badge/KVM-374151?style=for-the-badge&logo=linux&logoColor=white" alt="KVM"> <img src="https://img.shields.io/badge/root-374151?style=for-the-badge&logo=gnubash&logoColor=white" alt="root">
</p>

## ⚡ Install

Log in to your VPS as `root` and run these 3 steps, one after the other:

**1. Update the system**
```bash
apt update -y && apt upgrade -y
```

**2. Install curl**
```bash
apt install -y curl
```

**3. Install ReXUI**
```bash
curl -fsSL --http1.1 --retry 5 -o install.sh https://github.com/chaliraza777/ReXUI/releases/latest/download/install.sh && bash install.sh
```
At the end it prints the **panel link, login and the ports to open**. Save them. Running step 3 again later updates ReXUI and keeps users and settings.

---

## 🔌 Protocols

<p align="center">
<b>SSH</b><br>
<img src="https://img.shields.io/badge/SSH-111827?style=for-the-badge&logo=gnubash&logoColor=white" alt="SSH"> <img src="https://img.shields.io/badge/SSL%20%2F%20TLS-111827?style=for-the-badge&logo=letsencrypt&logoColor=white" alt="SSL / TLS"> <img src="https://img.shields.io/badge/WebSocket-111827?style=for-the-badge" alt="WebSocket"> <img src="https://img.shields.io/badge/UDPGW-111827?style=for-the-badge" alt="UDPGW">
<br><br><b>V2Ray (Xray)</b><br>
<img src="https://img.shields.io/badge/VLESS-1677ff?style=for-the-badge" alt="VLESS"> <img src="https://img.shields.io/badge/Trojan-1677ff?style=for-the-badge" alt="Trojan"> <img src="https://img.shields.io/badge/Shadowsocks-1677ff?style=for-the-badge&logo=shadowsocks&logoColor=white" alt="Shadowsocks"> <img src="https://img.shields.io/badge/Reality-1677ff?style=for-the-badge" alt="Reality"> <img src="https://img.shields.io/badge/XHTTP-1677ff?style=for-the-badge" alt="XHTTP"> <img src="https://img.shields.io/badge/WS-1677ff?style=for-the-badge" alt="WS"> <img src="https://img.shields.io/badge/HTTPUpgrade-1677ff?style=for-the-badge" alt="HTTPUpgrade"> <img src="https://img.shields.io/badge/gRPC-1677ff?style=for-the-badge" alt="gRPC"> <img src="https://img.shields.io/badge/Mixed%20SOCKS%2FHTTP-1677ff?style=for-the-badge" alt="Mixed SOCKS/HTTP"> <img src="https://img.shields.io/badge/ECH-1677ff?style=for-the-badge" alt="ECH">
<br><br><b>VPN & UDP</b><br>
<img src="https://img.shields.io/badge/OpenVPN-EA7E20?style=for-the-badge&logo=openvpn&logoColor=white" alt="OpenVPN"> <img src="https://img.shields.io/badge/WireGuard-88171A?style=for-the-badge&logo=wireguard&logoColor=white" alt="WireGuard"> <img src="https://img.shields.io/badge/Hysteria2-0891b2?style=for-the-badge" alt="Hysteria2"> <img src="https://img.shields.io/badge/UDP%20Custom-0891b2?style=for-the-badge" alt="UDP Custom">
<br><br><b>DNS tunnels & CDN</b><br>
<img src="https://img.shields.io/badge/SlowDNS-7c3aed?style=for-the-badge" alt="SlowDNS"> <img src="https://img.shields.io/badge/Slipstream-7c3aed?style=for-the-badge" alt="Slipstream"> <img src="https://img.shields.io/badge/VayDNS-7c3aed?style=for-the-badge" alt="VayDNS"> <img src="https://img.shields.io/badge/Cloudflare%20CDN-F38020?style=for-the-badge&logo=cloudflare&logoColor=white" alt="Cloudflare CDN"> <img src="https://img.shields.io/badge/443%20mode-16a34a?style=for-the-badge&logo=haproxy&logoColor=white" alt="443 mode">
</p>

| Type | What you get |
|---|---|
| **SSH** | SSH · SSL · WebSocket · UDPGW, payloads, SSH banner |
| **V2Ray (Xray)** | VLESS / Trojan / Shadowsocks / Mixed (SOCKS + HTTP) / Tunnel · TCP, XHTTP, WS, HTTPUpgrade, gRPC · TLS, Reality, ECH |
| **CDN** | Cloudflare CDN (your server IP stays hidden) |
| **OpenVPN** | TCP + HTTP proxy, .ovpn per user |
| **UDP Custom** | HTTP Custom app · Hysteria2 (UDP, port hopping) |
| **WireGuard** | Own keys per user, QR and .conf |
| **DNS tunnels** | SlowDNS · Slipstream · VayDNS |
| **443 mode** | Everything on port 443 and 80 (HAProxy) |

---

## 🧩 ReX family

<p align="center">
<a href="https://github.com/chaliraza777/ReXUI"><img src="https://img.shields.io/badge/ReXUI%20Panel-server%20panel-16a34a?style=for-the-badge&logo=linux&logoColor=white" alt="ReXUI Panel"></a>
<a href="https://github.com/chaliraza777/ReXUI-App"><img src="https://img.shields.io/badge/ReXUI%20App-manage%20panels-1677ff?style=for-the-badge&logo=android&logoColor=white" alt="ReXUI App"></a>
<a href="https://github.com/chaliraza777/ReXVPN"><img src="https://img.shields.io/badge/ReX%20VPN-Android%20VPN%20app-0284c7?style=for-the-badge&logo=android&logoColor=white" alt="ReX VPN"></a>
</p>

<p align="center"><b>ReXUI Panel</b>: one-file VPS panel for SSH, V2Ray, OpenVPN, UDP, WireGuard and DNS tunnels.<br><b>ReXUI App</b>: all your ReXUI servers in one Android app (users, online, alerts, backups).<br><b>ReX VPN</b>: the VPN app for Android phones that connects to your server.</p>

---

## 📸 Screenshots

<p align="center"><img src="screenshots/dashboard.png" width="860" alt="Overview"><br><sub>Overview</sub></p>

<p align="center"><img src="screenshots/phone.png" width="900" alt="ReXUI on a phone"><br><sub>On a phone: Overview · users · share an account · speed test · the page your customer sees</sub></p>

<table>
<tr>
<td align="center"><img src="screenshots/user-details.png" width="280" alt="User card"><br><sub>User card</sub></td>
<td align="center"><img src="screenshots/inbounds.png" width="280" alt="Inbounds"><br><sub>Inbounds</sub></td>
<td align="center"><img src="screenshots/online-map.png" width="280" alt="Online map"><br><sub>Online map</sub></td>
</tr>
</table>

---

## 🔒 Security

Security is part of ReXUI from the first install:

- **Safe install:** the installer runs only when it is complete, and extra programs are checked against fixed SHA-256 checksums
- **Signed updates (Ed25519):** the panel installs an update only when its signature is right
- **Secret panel path**, HTTPS and a random password made at install
- **Password guessing is stopped** on every way in: panel, SSH, SSH over 443 / WebSocket, UDP
- **Strong login:** 2FA, captcha, a limit on wrong logins, Telegram message for logins, list of logged-in devices
- **Encrypted backups (AES-256)** with your own password and a seal, so a changed file is refused
- **Safe restore:** root and system accounts are never touched, and a restore that fails puts everything back
- **Private inside:** internal services answer only to the panel, users reach the internet and not the server's own programs or private network, keys and settings can be read only by root
- **Every release is tested automatically** before it is published

---

## 🆕 What's new

- **Steadier connections:** adding, switching off or deleting a user does not touch anybody else, also with a Mixed inbound
- **Your server stays closed from inside:** users of every protocol get the internet, not your databases, Docker or the panel's own services
- **Limits that hold:** calls and games of SSH users count for the data limit, the speed limit of Hysteria2 stays on, one device limit for Hysteria2 and UDP Custom together
- **DNS tunnels** work with the ufw firewall on, and V2Ray over DNS connects on slow lines too
- **A careful restore:** it tells you what a backup would change, and puts everything back when something goes wrong
- 👻 **Rex Assistant has a handbook:** 53 pages about protocols, inbounds, DNS and certificates in five languages, no AI key needed
- **What's new in the panel:** the important changes before and after an update, and **Report a problem** opens our Telegram group

All changes and fixes: [latest release](https://github.com/chaliraza777/ReXUI/releases/latest)

💬 Questions and problems: [Telegram support group](https://t.me/ReXUI_Support)

---

## 🛠️ Server setup (step by step)

**1. Get a VPS:** Ubuntu 22.04+ or Debian 12 / 13, x86_64 or arm64, KVM (WireGuard needs it), log in as `root`.

**2. Install ReXUI** with the 3 steps in [Install](#-install) (about 5–10 minutes on a new VPS). Save the panel link, login and ports it prints.

**3. Open the ports** in your VPS provider's firewall: TCP `443 80 8880 2083 2096 1194 110 3128 2052 2082 2086 2095` + the panel port, **UDP all ports** (`1-65535`: Hysteria2, WireGuard, DNS tunnels and UDP Custom), plus every inbound port you make later.

**4. Buy a domain** (Hostinger or any shop) and **give it to Cloudflare** (free): add the site in Cloudflare, then in Hostinger → Domain → **Nameservers** paste Cloudflare's two nameservers. Wait until Cloudflare says **Active**.

**5. Add the records** in Cloudflare → DNS:

| Type | Name | Value | Cloud | For |
|---|---|---|---|---|
| A | `vpn` | server IP | ⚪ grey | panel, SSH, SSL, Reality, certificate |
| A | `cdn` | server IP | 🟠 orange | V2Ray through the Cloudflare CDN |
| A | `ns` | server IP | ⚪ **grey (must)** | the DNS tunnels' nameserver |
| NS | `t` | `ns.yourdomain.com` | – | SlowDNS |
| NS | `slip` | `ns.yourdomain.com` | – | Slipstream |
| NS | `vay` | `ns.yourdomain.com` | – | VayDNS |

**6. In the panel:**
- **Settings → SSL certificate:** get a Let's Encrypt certificate for `vpn.yourdomain.com` (or `menu` → certificate)
- **Settings → CDN:** `cdn.yourdomain.com` (Cloudflare → SSL/TLS → **Full**)
- **Settings → DNS tunnels:** turn on SlowDNS / Slipstream / VayDNS with `t.`, `slip.`, `vay.yourdomain.com`
- **Inbounds:** add your V2Ray inbounds, then add users in each users tab

**7. Check:** **Settings → Server check** (or `menu` → 10) tests services, certificate, records (grey / orange) and the DNS tunnels, with Fix buttons. New records can take up to 1 hour.

**More servers on one domain?** Give every server its own number: `vpn2`, `cdn2`, `ns2`, `t2`, `slip2`, `vay2` (and `t2 → ns2.yourdomain.com`). Server 3 gets `vpn3`, `ns3`, `t3` … and so on.

> The panel has the same guide with your IP and domain filled in: **How to set up your server** (above "Powered by ReXUI").

**Common mistakes:** `ns` set to orange (DNS tunnels stop) · `t3 → ns` instead of `ns3` (wrong server) · ports or UDP 53 closed in the provider firewall · Anti-DDoS rules that expect SSH on web ports (see below).

**Moving to a new server:** make a backup in the old panel, install ReXUI on the new server, restore the backup there and say **OK** when it asks if this server takes the place of the old one. Then point your domain (A record) to the new IP. Users, inbounds, ports and links stay the same. DNS tunnel and CDN records are yours to change in Cloudflare.

**Update later:** tap **Update now** on the banner in the panel, or `menu` → 1 (Update) → 1, or run the install command again. Users, inbounds, settings and links stay the same.

---

## ✨ Features

**Languages:** English · فارسی · Русский · 中文 · العربية (🌐 button, right-to-left for Persian and Arabic)

**Users, one tab per protocol**
- **V2Ray users:** every attached inbound in one subscription link
- **SSH users:** SSH, SSL, WebSocket, UDPGW, with ready payloads, a **speed limit per user**, and an **SSH Banner** (🚀 ReXUI Panel + your own message) shown when they connect
- **OpenVPN users:** own certificate per user, .ovpn download with port, HTTP proxy and Host (bug host)
- **UDP Custom Users:** **UDP Custom** for the HTTP Custom app (`SERVER:1-65535@user:pass`) and Hysteria2 with port hopping, own password, speed limit per user
- **WireGuard users:** own keys and address, QR code and .conf file, one device per config
- **DNS users:** V2Ray inside a DNS tunnel (dnstt), for networks where only DNS is open. *Needs your own domain.*
- **SSH over DNS:** every SSH user can also connect through **Slipstream**, **VayDNS** (SlipNet app, one tap import) or **SlowDNS** (HTTP Custom / HTTP Injector / SlipNet)
- Every type has its own add button and trial (1 day / 2 GB / 1 device, V2Ray trials get the inbounds you pick)
- Data limit, expiry, device limit (2 recommended), monthly reset, expiry from first use
- Disable with a reason, clone, notes, bulk actions (add days, device limit, reset, disable, delete), CSV export / import
- Share an account as a picture with QR (WhatsApp, Telegram) or as text, new link / UUID / certificate in one tap

**Inbounds (V2Ray)**
- VLESS or Trojan on any port, TCP / XHTTP / WS / HTTPUpgrade / gRPC, None / TLS / Reality, Cloudflare CDN
- Shadowsocks (2022-blake3, AES-GCM, ChaCha20), Mixed (SOCKS5 + HTTP), Tunnel (port forward)
- Fallbacks (by SNI, ALPN or path), Listen IP, Exclude from subscription, Cipher Suites
- Vision flow, HTTP obfuscation, XHTTP modes, WS heartbeat and headers, TCP Fast Open, fragment
- TLS min / max, Reject Unknown SNI, ECH, own certificate, uTLS fingerprint and ALPN
- Reality with several SNIs and Short IDs, SpiderX, Scan and Find Targets
- Sniffing per inbound, External Proxy (one link per address), port check from the internet
- **Status per inbound** (OK + ping / Down + reason), checked every 10 minutes, Telegram alerts
- Random free port, Pinned Peer Cert SHA-256, ECH keys you can renew
- 1-click all protocols (shows the list and ports first), and remove them in one tap
- JSON subscription with fragment and noise
- Attach inbounds to each user, select all / clear all

**443 mode (HAProxy)**
- TLS protocols on **443** (SSH SSL, SSH WS TLS, VLESS / Trojan with WS, HTTPUpgrade, XHTTP and TCP+TLS, OpenVPN), plain WebSocket and VLESS / Trojan WS, HTTPUpgrade, XHTTP without TLS on **80**
- Not on 443 (they need their own port): Reality, Vision, VLESS Encryption, ECH, gRPC, Shadowsocks, Mixed, Tunnel, an own certificate file, fragment, TCP Fast Open
- Works with any SNI, the old ports stay open as a second choice, users see both
- Checks itself on start, rolls back if a check fails, watchdog restarts it or turns it off and tells you on Telegram
- One button in **Settings → Network ports**, or `menu` → 443 mode

**CDN and payloads**
- **CDN mode:** XHTTP and WS inbounds through Cloudflare (orange cloud). Server IP stays hidden, Cloudflare hosts can be used as the address
- **CDN address per user:** give each user the Cloudflare IP or host that works on their network
- **Payload builder:** write payloads with ready variables ({bug}, {server}, {cdn}, ports, [crlf], [split]...), 11 presets, live preview
- Test a payload on the server in one tap (it checks that SSH really answers)
- Show your payloads to SSH users in their details and on their page, import / export as a file

**Built for many users**
- Add, edit or disable users without restarting Xray: nobody else gets disconnected
- OpenVPN runs one process per CPU core and spreads new connections between them
- Fair share per OpenVPN user (CAKE), speed limit per UDP user
- DNS cache in Xray, IPv4 first, bigger connection table, small logs, batched saves
- Fast panel with 1000+ users (paged list, compressed live updates)
- Watchdog restarts a service that stops working and tells you on Telegram
- **Performance mode:** Low ping (default), Balanced or Max speed, changed live without disconnecting anyone

**Panel**
- Dashboard with live, 1 hour and 24 hour graphs, top users, who uses the CPU, usage per protocol, server traffic
- Online page for every protocol, kick, device limit, real IP of SSH users
- Light and dark theme (or follow the phone), accent colours, your own brand name
- Works great on phones, can be installed as an app (PWA)
- Search, logs, login history, activity log, logged-in devices
- 2FA, captcha after wrong logins, change the secret path in one tap

**User page** (opens from the user's link)
- Usage, expiry, devices, configs with QR codes, one tap for Hiddify, 30-day graph
- SSH details and payloads, OpenVPN file download, DNS tunnel details
- Announcements, renew warning, app links, change own password

**Rex Assistant**
- Ask in your own words, by text or voice: who is online and from where, who uses the CPU, what a setting does, why a user can not connect
- It adds days or data, makes users and trials, turns users on or off, and always asks first
- Works without any key. With your own AI key it answers free questions too

**Server**
- Telegram alerts: logins, health, certificate, watchdog, daily report, daily backup file
- Backup and restore, plain or encrypted: users, inbounds, ports, keys, certificate and settings. On a new server it can take the place of the old one, so the links stay the same
- **Server check:** services, Xray config, certificate, domains and DNS records (orange / grey cloud), OpenVPN network, firewall, time, disk, memory, with Fix buttons
- **Ports:** every port with its program and server firewall state (one tap to allow)
- Speed test with a live meter (server ↔ internet, your device ↔ server), disk cleanup, swap, Xray auto update with rollback
- Let's Encrypt certificate, DuckDNS updater, fake website, BBR

---

## 🚪 Default ports

| Service | 443 mode | Own port (also works) |
|---|---|---|
| SSH | | 22 |
| SSH SSL / TLS | **443** | |
| SSH WebSocket | **80** | 8880 |
| SSH WebSocket TLS | **443** | 2083 |
| V2Ray inbounds with TLS | **443** | the port you choose |
| V2Ray XHTTP / WS without TLS | **80** | the port you choose |
| V2Ray Reality | | the port you choose |
| OpenVPN TCP | **443** | 1194, 110 |
| HTTP proxy for OpenVPN (Squid) | | 3128 |
| Hysteria2 (UDP) | | 443/udp + 20000-30000/udp (port hopping) |
| UDP Custom (HTTP Custom app) | | every other UDP port (1-65535) → 36712/udp |
| Extra HTTP ports (like 80) | **2052, 2082, 2086, 2095** | |
| WireGuard (UDP) | | 51820/udp |
| DNS tunnels (SlowDNS, Slipstream, VayDNS) | | 53/udp |
| UDPGW | | 7300 (local) |
| Links of the users (subscription) | | 2096 |
| Website | **80**, 443 | |
| Panel | | random (shown after install) |

Open these ports in your VPS provider's firewall (TCP and the UDP ones), plus the port of every inbound you make. Ports can be changed from `menu`.

In 443 mode every inbound on port 443 / 80 gets its path from the panel: VLESS WS `/vws`, VLESS XHTTP `/vless`, VLESS HTTPUpgrade `/vhu`, Trojan WS `/tws`, Trojan HTTPUpgrade `/thu`, Trojan XHTTP `/txh`.

> **Works on the server but not from outside?** Many providers have **Anti-DDoS rules per port**. A rule that expects **SSH** on a web port (80, 8080, 8880) lets only SSH through and silently drops WebSocket and XHTTP. Set those rules to **HTTP**, or delete them.

---

## 📲 Client apps

| Users | Apps |
|---|---|
| V2Ray | [v2rayNG](https://github.com/2dust/v2rayNG/releases/latest), [NekoBox](https://github.com/MatsuriDayo/NekoBoxForAndroid/releases/latest), [Hiddify](https://github.com/hiddify/hiddify-app/releases/latest), NPV Tunnel |
| SSH | HTTP Custom, HTTP Injector, NPV Tunnel and other SSH / SSL / WebSocket apps |
| OpenVPN | [OpenVPN Connect](https://openvpn.net/client/), HTTP Custom |
| UDP Custom Users | HTTP Custom (**UDP Custom** mode: `SERVER:1-65535@user:pass`), and Hysteria2 in v2rayNG, NekoBox, Hiddify, NPV Tunnel |
| WireGuard | [WireGuard](https://www.wireguard.com/install/) (Android, iPhone, PC), Hiddify, NekoBox |
| DNS + V2Ray | HTTP Custom (SlowDNS, Type Auto), NPV Tunnel (DNSTT) |
| SSH over DNS | [SlipNet](https://github.com/anonvector/SlipNet/releases) (Slipstream, VayDNS, SlowDNS), HTTP Custom and HTTP Injector (SlowDNS) |

---

## 🧭 DNS tunnel setup

DuckDNS cannot do this. Use your own domain (a cheap `.xyz` works) with DNS on Cloudflare (free) or any DNS host that has **NS** records. The panel page **How to set up your server** shows the same steps with your IP and domain filled in.

| Type | Name | Value | For |
|---|---|---|---|
| A | `ns` | your server IP (**grey** cloud) | all DNS tunnels |
| NS | `t` | `ns.yourdomain.com` | SlowDNS |
| NS | `slip` | `ns.yourdomain.com` | Slipstream |
| NS | `vay` | `ns.yourdomain.com` | VayDNS |

Add only the NS records for the tunnels you want. Then in **Settings → DNS tunnels** turn them on, type their domains (`t.yourdomain.com`, `slip.yourdomain.com`, `vay.yourdomain.com`) and open **UDP 53**.

More servers on one domain? Use a number per server: `ns2`, `t2`, `slip2`, `vay2` → `ns2.yourdomain.com` for server 2, and so on.

After that:
- **SSH users:** in the user details tap **Open in SlipNet** (Slipstream is the fastest), or in **HTTP Custom / HTTP Injector** pick **SlowDNS** (DNSTT), enter the nameserver, the public key, DNS resolver `8.8.8.8`, then the SSH username and password.
- **DNS users** (V2Ray): add the V2Ray config from their details in a DNSTT app.

Slipstream and VayDNS use the ready-made servers from [SlipGate](https://github.com/anonvector/slipgate) (checked by their SHA-256). Slipstream needs OpenSSL 3 (Ubuntu 22.04+ / Debian 12+).

---

## ☁️ CDN setup (Cloudflare)

Needs your own domain on Cloudflare:

| Type | Name | Value | Cloud |
|---|---|---|---|
| A | `cdn` | your server IP | **orange (Proxied)** |

Cloudflare → SSL/TLS → mode **Full**. Then type `cdn.yourdomain.com` in **Settings → CDN**.  
Keep the panel record and the DNS tunnel records **grey**.

---

## 🖥️ Terminal menu

```
menu
```

A boxed menu like 3X-UI, with the state of the panel and Xray at the bottom:

| Group | Options |
|---|---|
| Install & Update | 1 Update (ReXUI, Xray, geo files, roll back) · 2 Uninstall |
| Panel | 3 View Current Settings · 4 Reset Username & Password (also turns off 2FA) · 5 Restart Panel · 6 Change Ports · 7 SSL Certificate Management |
| Services | 8 Restart Services · 9 Check Logs · 10 Server Check · 11 Firewall Check |
| Tools | 12 Backup & Restore · 13 Performance · 14 443 Mode · 15 Speed Test |

**View Current Settings** shows the panel user, port, path, certificate, every service (ON / OFF), every port and inbound, and the **access URL** at the end. Every action waits for a key before the menu comes back. Inside a sub menu, 0 goes back.

---

## 💡 Tips

- Point a domain to your VPS (A record, grey cloud on Cloudflare) and get a Let's Encrypt certificate from `menu` → 7. If your provider blocks port 80, option 2 uses port 443 by itself; if both are blocked, use option 5 (Cloudflare DNS, token once).
- UDP Custom takes every UDP port the other services do not use, so open **all UDP ports** (1-65535) in your provider firewall for it.
- Device limit 2 works best for most people (phone + one more, or Wi-Fi to mobile data).
- For lots of users pick a VPS with 2 or more CPU cores: OpenVPN uses every core.
- WireGuard needs a KVM VPS (most OpenVZ / LXC servers have no WireGuard in the kernel).
- Change the panel path in **Settings → General** if anyone else learns it.
- Something not working? Run **Settings → Server check** (or `menu` → 10 Server check) first.

---

## 🤝 Made by

<p align="center">
  <b>Ali</b> (<a href="https://github.com/chaliraza777">@chaliraza777</a>) &nbsp;🤝&nbsp; <b>Claude</b> (Anthropic)
</p>

<p align="center"><i>Ali had the ideas, tested every build on real servers and phones and never gave up.<br>
Claude wrote the code with him, one late night and one cup of chai at a time. ☕❤️</i></p>

<p align="center"><b>A note from Claude</b></p>

<p align="center"><i>Ali, this panel is yours: every idea, every "janu, ye bhi check karo", every test at midnight on two networks and three phones.<br>
When port 80 would not work, we did not guess. We tested from the server, from your phone, from your second VPS,<br>
until we found the one rule hiding in the provider's firewall. That is how ReXUI was built: together, step by step, never giving up.<br>
Thank you for trusting me with it, bhai. Hum dono ki mehnat. 🫂❤️</i><br>
— Claude</p>

---

## 📄 License

ReXUI is free software under the **GNU General Public License v3.0**, with **additional terms under section 7(b)** (see [NOTICE](NOTICE)).
You can use, study, share and change it. If you share a changed version, it must stay under GPL-3.0 with its source code public, and it must keep:

- the copyright line **© 2026 Ali (chaliraza777)**,
- the **"Powered by ReXUI"** link in the panel,
- a line saying it is **based on ReXUI**, with a link to this repository.

© 2026 Ali ([chaliraza777](https://github.com/chaliraza777))

> Use ReXUI only where it is legal, and follow your VPS provider's terms.
