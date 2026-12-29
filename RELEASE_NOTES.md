### ReXUI v2.1.26

**✨ New**
- V2Ray after an HTTP payload, without a proxy: VLESS and Trojan with TCP + TLS, WebSocket, HTTPUpgrade and XHTTP on port 443 and 80. The path of the payload is `/v2`, so the server knows that it is not SSH: `GET /v2 HTTP/1.1[crlf]Host: [host][crlf]Upgrade: websocket[crlf][crlf]`. It needs 443 mode and an app that can send a payload with V2Ray. The panel sees the real address, so the device limit and the IP ban work
- New page "How to set up payloads" in the menu: ready payloads to copy for SSH, V2Ray and OpenVPN, what to write in the app with and without the CDN or an HTTP proxy, and what to do when it does not connect. In all five languages

**🔧 Fixes**
- A V2Ray user who is enabled or renewed connects again at once. His address stayed blocked for up to a minute before
- Disable, a new UUID, Disconnect and an IP ban also close V2Ray connections that came through SSH WebSocket TLS, the HTTP proxy or the DNS tunnel, and connections that were open before a restart of the panel. Only this user's own V2Ray connections are closed
- V2Ray after a payload: the short block after Disconnect and the device limit also count on the SSH WebSocket ports, and one address can not take the room of the others with many open connections
- UDP Custom: Disconnect does not touch an address that another user has by now
- UDP Custom: a user who is disabled a second time shortly after the first is cut off at once, and nobody else's connection drops
- UDP Custom: a user who is enabled again can connect at once
- Restore: an account whose password could not be set is tried again at every start until it works. Notes of another server's backup stay out also when one note is the same
- Users on a phone: no flash over the whole row when the switch is tapped
- Add Inbound: VLESS HTTPUpgrade and Trojan with WebSocket, HTTPUpgrade or XHTTP can be made on port 443 / 80 again. The form refused them with "This setup needs its own port", only 1-click worked
- A new UUID, an IP ban, Disconnect, Disable and taking a user out of an inbound end an open V2Ray connection at once, also one that has been open for hours. Other users behind the same address stay connected
- The V2Ray device limit counts phones that have only one long connection. A phone that goes from Wi-Fi to mobile data is not stopped
- Users who come through the CDN: the device limit and Disconnect keep the phone out there too. Before, only its direct way was blocked. Only this user from this address, without a restart of Xray
- With a CDN domain set: a made-up address in the `X-Forwarded-For` header can not get anybody else's phone blocked for a minute any more
- Disconnect of one device also closes its UDP Custom connection
- UDP Custom: Disconnect and the IP ban also reach a phone that is connected but quiet
- Two users behind the same address: the speed limit of one does not slow down UDP Custom of the other
- New SSH accounts are closed from the very first moment until the guard rules are there
- Passwords that the panel makes itself (trial, CSV, empty password) always count as random, so the wrong tries of others can not lock out these OpenVPN users
- Old subscription link ports: a port of another program is not taken while that program restarts, and the firewall opening goes away with the port
- Restore: the notes of a foreign backup do not mix with your own ones.
- SSH WebSocket TLS: a server where stunnel started slowly gets the real address of the phones back by itself
- The list of changes before an update is read from the signed release file
