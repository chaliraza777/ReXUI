### ReXUI v2.1.24

**🛡️ Safer**
- SSH users stay out of the programs inside your server also when the ufw firewall is on. If you use ufw, please update soon
- OpenVPN and WireGuard users can not open databases, Docker and similar services on your server. Websites, the panel and everything else work as before
- Restore shows you every inbound that opens a way for everybody without a login, and where it leads. If you do not know it, it comes back switched off
- SSH WS TLS: the panel sees the real address of the phone, so the device limit, the online map and the block against password guessing work there too
- The assistant also tells you about new UDP ports, monthly jobs and changed services on the server
- Server check says when a firewall rule of the speed limit or SlowDNS could not be set
- User names like "test" are hidden from the AI in more places
- The Reality site of a user is checked when a backup is restored
- New installation: a server where only SSH keys were allowed keeps that for root
- The installation goes on when the UDPGW download fails
- Turning on 2FA asks for your password
- Hysteria2 and UDP Custom users can not reach the inside of the server through 0.0.0.0. If you use one of them, please update soon
- An IP ban of a user holds for Hysteria2 and UDP Custom too, also for a connection that is open for a long time
- When you delete, switch off or move an inbound, its old port is closed in the ufw firewall
- A 2FA code works only once, also for requests at the same moment
- SSH, V2Ray, Hysteria2 and UDP Custom users can not open databases and the like on the public address of the server
- Two saves at the same moment can not break the settings any more, and only one Xray update runs at a time
- The panel can not be moved to a port that is taken inside the server
- Slow visitors can not hold up the panel, the links or the fake website
- With "hide names" on, addresses and places stay out of what the AI gets
- "Find my ID" for Telegram shows whose chat it found and asks first
- A new UUID also makes a new key for the WireGuard inbounds and disconnects who is in with the old config
- When you keep your own Telegram settings in a restore, the alerts, the daily report and the backup to Telegram stay as they are too
- Restore asks before it adds notes to Rex Assistant, and leaves out notes with passwords
- DNS tunnels work when the ufw firewall is on
- V2Ray over the DNS tunnel also connects on a slow DNS line

**👤 Users and limits**
- With a Mixed (SOCKS / HTTP) inbound, adding, disabling or deleting a user no longer cuts off all V2Ray users for a moment
- If one port of V2Ray does not open, the panel no longer restarts Xray every 10 minutes and cuts everybody off
- A phone on the DNS tunnel can be disconnected from the panel
- If the panel stops right after a change, V2Ray still gets the new settings at the next start
- A banned address is refused by OpenVPN at the login already
- UDP of SSH users (calls, games, video over UDPGW) now counts for their data limit
- The traffic of SSH users is counted by the firewall on Debian 13 and Ubuntu 26.04 too
- The data limit ends the connection sooner on fast lines, and a usage reset really starts at zero
- A new password closes the connections that were made with the old one, and a disabled user stays locked
- If V2Ray does not accept a change, the panel tells you, and ended users are cut off anyway
- One address can not take all places for SSH logins
- Disconnecting one UDP Custom user no longer disconnects the others after a panel restart
- Apps show the exact end of an account
- A mistake while adding or editing a user changes nothing, and a deleted or disabled user can not stay behind on the server
- A usage reset also clears what Xray and the other services still hold
- Hysteria2 and UDP Custom share one device limit
- The speed limit of a Hysteria2 user stays on also after many hours, and after a restart of the panel
- A new user with the name of a deleted one never gets his old WireGuard keys
- Short OpenVPN sessions count for the data limit too
- IP bans follow a user who gets a new name, and end when he is deleted
- The port of the subscription links is checked every day. If it was closed later, the links use the panel port until it is open again

**💾 Backups**
- A restore opens the firewall only for ReXUI's own ports, and names more of what it changes
- A failed restore puts the Telegram settings back too, and addresses in the links are checked
- When the daily backup can not be sent to Telegram, the panel tries three more times and tells you if it still did not work
- If the inbounds file and its copy are both damaged, the inbounds come back from the daily backup
- A failed restore leaves no new users behind, and a disabled user stays disabled in a CSV import
- The copy from before a restore is in the restore list of the terminal menu, and is deleted after a week

**🆕 Updates**
- After an update the panel shows the most important changes: how it was before, and how it is now. From this version on you see them before you press Update too
- Report a problem: a button in the menu copies a short report (versions and stopped services, no names, addresses or passwords) and opens our Telegram group
- The installer says what its last step does, and a download that stands still gives up instead of waiting for ever

**👻 Rex Assistant**
- He has a handbook now: 53 pages about protocols, inbounds, DNS, certificates and more, in English, Persian, Russian, Chinese and Arabic. No AI key is needed

Users, links and settings stay as they are
