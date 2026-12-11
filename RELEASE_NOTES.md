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
