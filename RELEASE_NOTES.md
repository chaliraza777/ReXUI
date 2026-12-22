### ReXUI v2.1.20

**✨ New**
- **1-click all protocols:** shows the exact list and ports before it adds them (up to 20), and says why something was skipped.
- **New user card:** a colour for every protocol; usage, expiry, devices and connection at the top; Edit, Share and Disable in one place.
- **Empty box = unlimited** in every user form (days, data, devices, speed).
- **"Name is already used" says where:** in which user list, or a Linux account.
- **Google DNS (8.8.8.8)** is the default on new servers. A DNS you saved before stays.
- **VayDNS** SlipNet links and details carry query length 253 for more speed.
- **Encrypted backup download** with your own password. Keep the password: without it the file can not be opened.
- Login opens the Overview, a refresh stays on the page you were on.
- Telegram message when an open login is used from a new network.

**🔒 Security**
- Restore never touches root or system accounts, and asks before it changes your Telegram settings or backup password.
- Encrypted backups have a seal: a changed file is refused. Older encrypted backups still open, with a warning. New ones need this version or newer.
- Stronger limits for wrong logins, 2FA codes and passwords on the user page, also when many tries come at once.
- With 2FA on, changing the panel login asks for the 6-digit code.
- Internal ports are for the panel only. SSH, V2Ray, UDPGW and all user ports work as before.
- Extra programs are checked against fixed checksums, installer files and settings can be read only by root.
- Text that looks like a formula is saved as text in the CSV export.

**🛠️ Fixes**
- Online status ends soon after a disconnect: SSH at once, V2Ray and UDP Custom in about 30 seconds, WireGuard in about 45.
- UDP Custom: a device that was quiet for a while is counted again when it comes back.
- Unusual values in settings give a clear message instead of "Server error".
- Terminal menu → 7 (SSL Certificate): 0 goes straight back to the menu.

Your users do not need to change anything: links, configs, passwords and ports stay the same.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`. Services restart, so connections can drop for a moment.
