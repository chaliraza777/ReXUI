### ReXUI v2.1.21

**✨ New look**
- **Overview:** one big card with the state of your server, today's traffic and the live speed, then clear tiles and graphs.
- **Two themes, Light and Dark** (or follow the phone). Dark is real black, it saves battery on AMOLED screens. Colourful icons, purple is the new default colour, all other accent colours are still there.
- **User card:** usage, expiry, devices and today at the top; every config in one short row with port, QR and copy. The first five are shown, the rest on a tap.
- **Customer page:** the same new card, much shorter. Links and configs open on a tap, *Add to Hiddify* with one tap, SSH host, name and password copy with a tap.
- **Share an account:** as a picture with QR (light or dark) or as text.
- **Users and inbounds on a phone:** clean rows, nothing to scroll sideways.

**🚀 New**
- **Speed test with a live meter** for the server and for your own device. The device test now measures the real ping and speed.
- **Who uses the CPU:** which user and which service takes how much, live.
- **Trials ask which inbounds to give.** A trial is for 1 device, the Trial button has its own colour.
- **Set for port 443:** changes port, TLS 1.2 / 1.3, ALPN, flow and the pinned certificate in one tap. Switching an inbound from Reality to TLS shows a short note first.
- **Guide:** how to open the panel while you are connected to the same server with OpenVPN.
- **VayDNS** links use query length 200: works on more networks.
- All new texts in English, فارسی, Русский, 中文 and العربية.

**⚡ Lighter and faster**
- The panel needs about 28 MB of memory after the start instead of 64 MB, and gives free memory back to the system.
- An open panel keeps one connection for its live numbers: less work for the server and the phone.

**🔒 Security**
- Users of every protocol reach the internet, not the server's own programs, its private network or the cloud's metadata address.
- Guessing SSH passwords over 443 or WebSocket is blocked too. Customers with an old password in their phone are not.
- Limits for unfinished connections on the WebSocket port.
- Restore checks every value, never opens an expired or disabled account, and puts everything back if something fails.
- `users.json` always has a copy: after a power cut or a full disk the panel goes on with the last good list.
- Private keys and temporary files can be read only by root from the first moment.

**🛠️ Fixes**
- A cloned user gets an own UUID and password.
- Restore of a backup with many users works.
- A double tap on the on / off switch no longer turns it back.
- One device limit for SSH and V2Ray together, and a phone that moves from Wi-Fi to mobile data is not counted twice.
- Long config names are no longer cut.
- Uninstall also removes the private keys and the opened ports.
- If getting a certificate is stopped half way, port 443 comes back by itself.
- Many small layout, colour and translation fixes.

Your users do not need to change anything: links, passwords and ports stay the same.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`. Services restart, so connections can drop for a moment.
