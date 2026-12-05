<div align="center">

<h1><b>ReXUI</b></h1>

**🌐 English · فارسی · Русский · 中文 · العربية**

**One panel for SSH, V2Ray, OpenVPN, UDP Custom, WireGuard and DNS tunnels, with a one-file installer.<br>Everything on port 443 and 80.**

![version](https://img.shields.io/badge/version-2.1.0-1677ff) ![license](https://img.shields.io/badge/license-GPL--3.0-16a34a) ![os](https://img.shields.io/badge/Ubuntu%20%7C%20Debian-x86__64%20%7C%20arm64-6b7385)

</div>

### Protocols

| Type | What you get |
|---|---|
| **SSH** | SSH · SSL · WebSocket · UDPGW, payloads, SSH banner |
| **V2Ray (Xray)** | VLESS / VMess / Trojan · TCP, XHTTP, WS, HTTPUpgrade, gRPC · TLS, Reality, ECH |
| **CDN / Cloud front** | Cloudflare CDN · Google Cloud Run · Docker host (Render, Koyeb, Railway…) |
| **OpenVPN** | TCP + HTTP proxy, .ovpn per user |
| **UDP Custom** | HTTP Custom app · Hysteria2 (UDP, port hopping) |
| **WireGuard** | Own keys per user, QR and .conf |
| **DNS tunnels** | SlowDNS · Slipstream · VayDNS |
| **443 mode** | Everything on port 443 and 80 (HAProxy) |

---

## What's new in 2.1.0

- **Cloud front: Google Cloud Run or any Docker host** (Render, Koyeb, Railway…). Public `caddy:2` image, ready start command and Dockerfile
- **"What you need" note** on the Cloud front card, and a full step-by-step guide below (*Cloud front setup*)

## What was new in 2.0.9

- **Cloud VMs:** DigitalOcean, Akamai, AWS, Google, Azure… detected, with the exact cloud firewall ports to open, real public IP, swap on 1 GB servers, clear message on Docker / Cloud Run, `menu` → Server Info
- **Google Cloud Run front:** users connect to xxx.run.app, Google passes the traffic to your server
- Sidebar **Check for update** only checks (it also opened the setup guide)
- Backup / Restore keeps the SSH banner, the rainbow name and the update switch
- The ReXUI update card is in **Settings → General → ReXUI update**

## What was new in 2.0.8

- **Uptime on the front page:** the last 7 days in 15-minute boxes, % per day, and the last problems (what stopped, how long, restarted by the panel or not)
- **Change ports from the panel:** Settings → Network ports, tap ✏️ next to a port. The panel checks the port, opens it in ufw and restarts the service
- **Update button in the sidebar:** Check for update, or a green **New update** when a new version is out
- **Update check on / off** in Settings → General → ReXUI update
- **Rainbow name in the SSH banner:** your own name (up to 20 letters) in rainbow colours at the top, the open source line and GitHub link always stay

## What was new in 2.0.7

- **Speed limit per user:** a new **Speed limit** box when you add or edit a user (Full by default, quick buttons Full / 5 / 10 / 20 / 50 Mbps). Works for SSH (every way: SSH, WebSocket, SSL, DNS tunnels), OpenVPN, WireGuard and UDP Custom (download). The user list shows ⚡ 10 Mbps under the name
- **Update from the panel:** the "new version" banner now has **Update now**: the panel updates itself, shows each step, restarts and asks you to log in again. No terminal needed. A backup is saved first
- The panel now looks for a new ReXUI version **every hour** (was every 6 hours), and Settings → Tools has **Check for update**
- Form headings are darker and bolder, easier to read
- **5 languages:** English, فارسی, Русский, 中文, العربية. Tap 🌐 to switch. Persian and Arabic are right-to-left. Users' pages are translated too, each person picks their own language

## What was new in 2.0.6

- **UDP Custom** for the HTTP Custom app (UDP Custom mode), built in and always on. UDP Custom Users paste `SERVER:1-65535@user:pass`. Usage, expiry, device limit and online count work like every other user type. Runs on the open-source Hysteria v1, built on your server with a small ReXUI patch for the HTTP Custom login (amd64 and arm64, the first install takes 2–5 minutes longer)
- **SSH Banner:** a glowing button on the SSH Users page. Every SSH user sees a **🚀 ReXUI Panel 🚀** banner when they connect, plus your own message (colours and bold, live preview, on / off)
- **Extra HTTP ports in 443 mode:** 2052, 2082, 2086 and 2095 (the Cloudflare HTTP ports) work like port 80
- **SSL when port 80 is closed:** the certificate is made through port 443 instead, and renews the same way. New `menu` option: **Cloudflare DNS certificate** (needs no open port, asks for a token once)
- Fixes: a 1-day user now gets exactly 24 hours (was up to 2 days), install on **Ubuntu 26** (BadVPN), Cloudflare DNS certificates now renew on their own
- **1-click all protocols** now adds one inbound of every kind you do not have yet: VLESS and Trojan with TCP, XHTTP, WS and HTTPUpgrade, with TLS, Reality and without TLS
- New VPS: the installer runs `apt update` + `apt upgrade` first
- "Users" everywhere, and UDP users are now **UDP Custom Users**

## What was new in 2.0.5

- **⚡ Speed test page** (link above "How to set up your server"): full Speedtest by Ookla results for your server (download, upload, ping, jitter, latency while downloading / uploading, packet loss, ISP, public IP, test server, data used, result link and picture), choice of test server, live progress, history of the last 10 tests, plus a test from your own phone / PC to the server
- "Failed to fetch" when you add or edit an inbound while connected through the same server: fixed

## What was new in 2.0.4

- **Two faster DNS tunnels for SSH users:** **Slipstream** (QUIC, the fastest) and **VayDNS** (KCP), next to SlowDNS. In our test on the same phone and network: Slipstream 2–3 Mbps, VayDNS 1–2 Mbps, SlowDNS about 0.7 Mbps (your speed depends on the network and the DNS resolver)
- **All DNS tunnels share UDP 53:** each tunnel has its own domain (`t.`, `slip.`, `vay.`) and the server sends every DNS packet to the right one
- **One tap import for SlipNet:** every SSH user gets an **Open in SlipNet** link for each tunnel (Slipstream, VayDNS and SlowDNS)
- **Settings → DNS tunnels:** turn each tunnel on or off, set its domain, see the NS record to add, the public key and the status
- **How to set up your server:** a new page (link above "Powered by ReXUI") that shows step by step which records to add in Cloudflare (vpn, cdn, ns, t, slip, vay), with your own IP and domain filled in
- **DNS users (V2Ray) are counted per device**, and the device limit works for them too
- Fixes: inbound status ping (ms) shows again, SlowDNS with a payload, SSL / WS TLS now also work on IPv6

## Server setup (step by step)

**1. Get a VPS:** Ubuntu 22.04+ or Debian 12 / 13, x86_64 or arm64, KVM (WireGuard needs it), log in as `root`.

**2. Install ReXUI** (one command, about 5–10 minutes on a new VPS):
```bash
bash <(curl -fsSL https://raw.githubusercontent.com/chaliraza777/ReXUI/main/install.sh)
```
No `curl` on the VPS? Run `apt update -y && apt install -y curl` first. On a new VPS the installer runs `apt update` and `apt upgrade` by itself.
At the end it prints the **panel link, login and the ports to open**. Save them.

**3. Open the ports** in your VPS provider's firewall: TCP `443 80 8880 2083 1194 110 3128 2052 2082 2086 2095` + the panel port, **UDP all ports** (`1-65535`: Hysteria2, WireGuard, DNS tunnels and UDP Custom), plus every inbound port you make later.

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

**Update later:** tap **Update now** on the banner in the panel, or `menu` → 1 (Update) → 1, or run the install command again. Users, inbounds, settings and links stay the same.

---

## Features

**Languages:** English · فارسی · Русский · 中文 · العربية (🌐 button, right-to-left for Persian and Arabic)

**Users, one tab per protocol**
- **V2Ray users:** every attached inbound in one subscription link
- **SSH users:** SSH, SSL, WebSocket, UDPGW, with ready payloads, a **speed limit per user**, and an **SSH Banner** (🚀 ReXUI Panel + your own message) shown when they connect
- **OpenVPN users:** own certificate per user, .ovpn download with port, HTTP proxy and Host (bug host)
- **UDP Custom Users:** **UDP Custom** for the HTTP Custom app (`SERVER:1-65535@user:pass`) and Hysteria2 with port hopping, own password, speed limit per user
- **WireGuard users:** own keys and address, QR code and .conf file, one device per config
- **DNS users:** V2Ray inside a DNS tunnel (dnstt), for networks where only DNS is open. *Needs your own domain.*
- **SSH over DNS:** every SSH user can also connect through **Slipstream**, **VayDNS** (SlipNet app, one tap import) or **SlowDNS** (HTTP Custom / HTTP Injector / SlipNet)
- Every type has its own add button and trial (1 day / 2 GB)
- Data limit, expiry, device limit (2 recommended), monthly reset, expiry from first use
- Disable with a reason, clone, notes, bulk actions (add days, device limit, reset, disable, delete), CSV export / import
- Share card image with QR for WhatsApp, new link / UUID / certificate in one tap

**Inbounds (V2Ray)**
- VLESS or Trojan on any port, TCP / XHTTP / WS / HTTPUpgrade, None / TLS / Reality, Cloudflare CDN
- Vision flow, HTTP obfuscation, XHTTP modes, WS heartbeat and headers, TCP Fast Open, fragment
- TLS min / max, Reject Unknown SNI, ECH, own certificate, uTLS fingerprint and ALPN
- Reality with several SNIs and Short IDs, SpiderX, Scan and Find Targets
- Sniffing per inbound, External Proxy (one link per address), port check from the internet
- **Status per inbound** (OK + ping / Down + reason), checked every 10 minutes, Telegram alerts
- Random free port, Pinned Peer Cert SHA-256, ECH keys you can renew
- 1-click all protocols, and remove them in one tap
- JSON subscription with fragment and noise
- Attach inbounds to each user, select all / clear all

**443 mode (HAProxy)**
- TLS protocols on **443** (SSH SSL, SSH WS TLS, VLESS / Trojan with WS, HTTPUpgrade, XHTTP and TCP+TLS, OpenVPN), plain WebSocket and VLESS / Trojan WS, HTTPUpgrade, XHTTP without TLS on **80**
- Not on 443 (they need their own port): Reality, Vision, VLESS Encryption, ECH, an own certificate file, fragment, TCP Fast Open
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
- **Performance mode:** Low ping, Balanced or Max speed, changed live without disconnecting anyone

**Panel**
- Dashboard with live, 1 hour and 24 hour graphs, top users, usage per protocol, server traffic
- Online page for every protocol, kick, device limit, real IP of SSH users
- Light (default), dark and black themes, accent colours, your own brand name
- Works great on phones, can be installed as an app (PWA)
- Search, logs, login history, activity log, logged-in devices
- 2FA, captcha after wrong logins, change the secret path in one tap

**User page** (opens from the user's link)
- Usage, expiry, 30-day graph, configs with QR codes
- SSH details and payloads, OpenVPN file download, DNS tunnel details
- Announcements, renew warning, app links, change own password

**Server**
- Telegram alerts: logins, health, certificate, watchdog, daily report, daily backup file
- Backup and restore (OpenVPN certificates and DNS key included)
- **Server check:** services, Xray config, certificate, domains and DNS records (orange / grey cloud), OpenVPN network, firewall, time, disk, memory, with Fix buttons
- **Ports:** every port with its program and server firewall state (one tap to allow)
- Speed test, disk cleanup, swap, Xray auto update with rollback
- Let's Encrypt certificate, DuckDNS updater, fake website, BBR

---

## Default ports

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
| Website | **80**, 443 | |
| Panel | | random (shown after install) |

Open these ports in your VPS provider's firewall (TCP and the UDP ones), plus the port of every inbound you make. Ports can be changed from `menu`.

In 443 mode every inbound on port 443 / 80 gets its path from the panel: VLESS WS `/vws`, VLESS XHTTP `/vless`, VLESS HTTPUpgrade `/vhu`, Trojan WS `/tws`, Trojan HTTPUpgrade `/thu`, Trojan XHTTP `/txh`.

> **Works on the server but not from outside?** Many providers have **Anti-DDoS rules per port**. A rule that expects **SSH** on a web port (80, 8080, 8880) lets only SSH through and silently drops WebSocket and XHTTP. Set those rules to **HTTP**, or delete them.

---

## Client apps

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

## DNS tunnel setup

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

## CDN setup (Cloudflare)

Needs your own domain on Cloudflare:

| Type | Name | Value | Cloud |
|---|---|---|---|
| A | `cdn` | your server IP | **orange (Proxied)** |

Cloudflare → SSL/TLS → mode **Full**. Then type `cdn.yourdomain.com` in **Settings → CDN**.  
Keep the panel record and the DNS tunnel records **grey**.

---

## Cloud front setup (Google Cloud Run / Docker host)

> **Note:** the front is **not** a server. It only passes traffic to your ReXUI server.
> So first you always need **one VPS with ReXUI** (Ubuntu 22 / 24, 1 GB RAM is OK). ReXUI does **not** install inside Docker.

**What you need**
- One VPS: DigitalOcean, Akamai / Linode, Vultr, Hetzner, AWS, Google Cloud… any provider
- For the front, one of these:
  - **Google Cloud Run:** a Google account with billing on
  - **Docker host:** an account on Render, Koyeb, Railway or similar (a free plan is fine for a test)

**1. Install ReXUI on the VPS**  
Run the install command (see *Server setup*). At the end it shows the panel link and login. If your provider has a cloud firewall, open the ports it shows (also in `menu` → 16 Server Info).

**2. Turn on 443 mode**  
Panel → Settings → Network ports → **443 mode** on. The front needs it.

**3A. Front with Google Cloud Run**
1. Panel → Settings → CDN → **Cloud front** → Where: **Google Cloud Run**
2. Pick a region → **Copy command**
3. console.cloud.google.com → a project with billing → **Cloud Shell** (>_) → paste → Enter (answer `y` if it asks)
4. After 1-2 minutes it shows `Service URL: https://….run.app` → paste it in the panel → **Test** → **Save**

**3B. Front with a Docker host (Render / Koyeb / Railway…)**
1. Panel → Settings → CDN → **Cloud front** → Where: **Docker host**
2. On the host: New app → **Deploy an existing image**
   - Image: `caddy:2`
   - Port: `8080`
   - Start command: copy it from the panel (**Copy command**)
3. Host only takes a GitHub repo? Make a repo with one file named `Dockerfile`, paste the text from **Copy Dockerfile**, deploy it
4. The host gives an address like `https://xxx.onrender.com` → paste it in the panel → **Test** → **Save**

**4. Turn it on for users**  
Panel → Inbounds → open a **WS** or **XHTTP** inbound → Stream → **Through cloud front** on → Save.  
Users refresh their subscription and get one more config: **· Cloud Run** or **· Relay**.

**Good to know**
- Only V2Ray WS / XHTTP go through the front (not SSH, UDP or DNS tunnels)
- Google charges for traffic after a small free part. Set a budget alert
- Free Docker plans sleep when unused (the first connection can take about a minute), have monthly traffic limits, and some cut long connections
- Something fails? Send a screenshot of the **Test** result. Never share your logins

---

## Terminal menu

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

## Tips

- Point a domain to your VPS (A record, grey cloud on Cloudflare) and get a Let's Encrypt certificate from `menu` → 7. If your provider blocks port 80, option 2 uses port 443 by itself; if both are blocked, use option 5 (Cloudflare DNS, token once).
- UDP Custom takes every UDP port the other services do not use, so open **all UDP ports** (1-65535) in your provider firewall for it.
- Device limit 2 works best for most people (phone + one more, or Wi-Fi to mobile data).
- For lots of users pick a VPS with 2 or more CPU cores: OpenVPN uses every core.
- WireGuard needs a KVM VPS (most OpenVZ / LXC servers have no WireGuard in the kernel).
- Change the panel path in **Settings → General** if anyone else learns it.
- Something not working? Run **Settings → Server check** (or `menu` → 10 Server check) first.

---

## Made by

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

## License

ReXUI is free software under the **GNU General Public License v3.0**.  
You can use, study, share and change it. If you share a changed version, it must stay under GPL-3.0 with its source code public, and keep the credit to ReXUI.

© 2026 Ali ([chaliraza777](https://github.com/chaliraza777))

> Use ReXUI only where it is legal, and follow your VPS provider's terms.
