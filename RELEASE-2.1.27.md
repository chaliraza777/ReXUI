### ReXUI v2.1.27

**✨ New**
- A more compact look on the computer and the phone. The menu is one short list without scrolling, and Log out is at the top
- On the phone: a much smaller top bar, a tab for Inbounds at the bottom, and more of the page on the first screen
- On the phone: an inbound needs less room, with protocol, port and TLS next to its state, and a tap on a text that ends in "…" shows all of it
- TCP Fast Open works on port 443 and 80 too (443 mode). It needed a port of its own before
- "Check now" on the Inbounds page asks the internet again every time. Before, the answer of the last 10 minutes was shown again

- Version and credit stand together at the top of the panel
- CSV file: a new column "inbounds" says which inbounds a user gets. Empty = all, as before, "none" = no inbound

**🔧 Fixes**
- A trial user who gets more days becomes a normal user. Before, he was deleted when his time or data ended
- The assistant: "remove the days / data" takes them away again, it never asks to delete the user
- Own payloads: V2Ray and OpenVPN work also when their path stands only in the part after [split]
- A user whose inbounds were all deleted does not get the next new one by itself
- The user page counts the last day like the panel: "Today", not "1 day"
- The panel could stop doing anything until its restart when a user got a new UUID or a new name in the same second in which Xray restarted
- UDP Custom and the port hopping of Hysteria2: their firewall rules are changed in one step now, and only when something changed. Before, they were built again every minute, and a new connection in that moment failed
- Inbound alerts of Telegram stay on when the settings are saved
- V2Ray users who were made before the first inbound get the first inbounds
- Restore: inbounds on port 443 and 80 come back also when 443 mode is still off on the new server
- An inbound can always be turned off, also when its certificate file is gone or 443 mode is off
- Traffic of the server: OpenVPN, WireGuard and SSH with a speed limit are counted once, not twice
- OpenVPN straight on port 443: the panel sees the real address, so the IP ban and the map work there too, and it uses all CPU cores
- The Back button of the phone closes only the open window
- The graph in the big card of Overview is not cut off any more, and small traffic is visible next to a peak
- The assistant says it when the inbounds of a user do not answer, shows download and upload the right way round, opens the right page for logins, and does not say that a pasted certificate renews itself
- News about an update comes only when the update is really there to install, and the message about a finished update comes once
- The window of an update shows the step it is at
- A restart of the panel does not send the daily backup and the daily report again
- V2Ray goes on running during most of an update
- Editing a user keeps his own SNI and Host
- "Block email port 25" works for OpenVPN users within a minute, without a restart
- The first or last user of a WebSocket inbound does not restart Xray for everybody any more
- Bulk "Set device limit" leaves WireGuard users at one device
- Reality Watch can not undo a change of the owner that was made during its check
- The old default Reality inbound follows its listen address
- A speed test that says nothing any more ends after 3 minutes
- Menu: a backup knows the address of its server, a changed port restarts only what uses it, old V2Ray ports are free to use, and uninstall closes all the ports it opened
- The login page says it when there is no internet
- On the phone: a card that is opened from the search is not hidden behind the bar, the chosen settings tab is in view, and the Russian page does not move sideways
- Clearer texts, and missing translations in Persian, Russian, Chinese and Arabic
