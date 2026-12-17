### ReXUI v2.1.19 — faster on busy servers

- **⚡ Less CPU on big servers.** Measured with 700 users: the panel's 10-second background work went from about 50 ms to about 20 ms of CPU each time.
  - Xray settings are no longer rebuilt from a fresh read of the whole users file every 10 s (it is read once per change).
  - Panel settings are read once per change, not 100+ times a minute.
  - SSH user lookups are cached for a minute (and refreshed at once when a user is added or deleted).
  - Users and settings files are written in one go (faster saves).
- **📡 Cores checked:** Xray (installs and updates the latest, with the panel's own updater), Hysteria2 2.13.0, SlipGate 1.6.8 (Slipstream / VayDNS), dnstt: all current. Tip: Xray's latest release is a security update, use *Settings → Xray core → Update* (or turn on automatic updates).
- Full panel scan again (light, dark, phone, every Save button, user pages): no problems.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`.

---

### ReXUI v2.1.18 — encrypted Telegram backups, credit protection

- **🔐 Telegram backups are encrypted (AES-256).** Set a **backup password** in Settings → Telegram alerts. Daily and manual backups go to Telegram only encrypted; without a password nothing is sent and you get a reminder.
  - **Restore:** panel → Backup → Restore asks the password. Terminal: `menu → Backup & Restore` asks it too. On a PC: `openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -in FILE -out backup.json`
  - The password never goes to the browser, and it comes back with a restore.
- **©️ Credit protection:** copyright and GPL-3.0 section 7(b) attribution terms in every file (see NOTICE): copies and changed versions must keep the ReXUI copyright, the "Powered by ReXUI" link and say they are based on ReXUI.
- **🛡️ Security audit:** every place where names, notes or other text are shown in the panel and on user pages was checked: all of it is escaped (no XSS found).
- **🔏 Signed update:** this is the first update that the panel checks with its signature before installing.
- Full panel scan again (light, dark, phone, every Save button, user pages): no problems.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`.

---

### ReXUI v2.1.17 — signed updates

- **🔏 Signed updates.** Every release now comes with `install.sh.sig`, an Ed25519 signature. The panel ("Update now") and `menu → 1 (Update)` download the new version and **run it only if the signature is right**. A changed or unsigned file is never run as root, and you get a Telegram alert. From this version on, even someone who got into the GitHub account could not push a fake update to your servers.
- **Fixed: "Block torrent" could not be turned on.** The checkbox shared its name with the reboot time box, so it was disabled and saved wrongly. It now works and is remembered. It blocks torrent only (TCP), games and websites are not affected.
- **Fixed: Appearance colours** were stacked on top of each other; they are in one row again.
- Full panel scan: every settings card in light, dark and mobile, every Save button, user pages: no other problems found.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`.

---

### ReXUI v2.1.16 — gaming fix

- **Games work again (PUBG Mobile, Free Fire, COD, MLBB…).** Since 2.1.8 the torrent filter could mistake game traffic for torrent and block it. It now checks TCP only.
- **Torrent block is off by default.** This update turns it **off once** on every panel and sets the performance mode to **Low ping**. You can change both in Settings; later updates keep your choice.
- Quiet lobby / matchmaking traffic is no longer dropped: longer UDP timeouts (60s / 300s), Hysteria2 idle timeout 180s.
- Bigger UDP buffers: less packet loss on UDPGW and V2Ray UDP.
- With ad blocking on, game servers are never blocked.
- Fixed: the user page did not open for V2Ray users with a DNS tunnel.
- User page "Get the app": 4 apps shown as a 2×2 grid.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`.

---

### ReXUI v2.1.15

- Fixed: the **ReXUI App** and **ReX Tunnel** links in the sidebar opened "How to set up your server" instead of the download page.
- The two app links now have a short grey line under them: *Manage your panels with the app* and *To use your VPN configs*.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`.
