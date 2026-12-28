### ReXUI v2.1.25

**✨ New**
- OpenVPN inside SSL, inside WebSocket, and inside both. It uses the same ports as SSH WebSocket, so there is no new port to open; with 443 mode on it works on 443 and 80. Choose it under Connection when you download the .ovpn file. It needs an app that can put OpenVPN in SSL or WebSocket
- The panel sees the real address of these phones, so the device limit, the IP ban and the online map work for them too
- OpenVPN login with username and password: one .ovpn file for all users, everybody types the own name and password. Choose it under Login when you download the file. The files with a certificate that you gave out before go on working
- Overview shows how many of the services are running, and whether the CDN and the DNS tunnels have a domain
- Restore is one clear screen: what comes back, what stays, then the progress and the result
- Install is one command now. It updates the system by itself
- Rex Assistant is alive: it thinks, yawns, sleeps on the top card, is afraid when a service stops and glad when a user is made. Who wakes it up gets a quarrel. Do not shake it
- Rex Assistant understands loose Roman Urdu spelling and numbers as words, and remembers the user of the last question: "isko 5 din do"

**🔧 Fixes**
- After a restore or an update, the OpenVPN of every CPU core takes the new certificates and settings. Before, some connections could fail until the next restart of the server
- A new OpenVPN password disconnects a phone that is still in with the old one
- A UUID typed in the edit form works like the New UUID button: the old WireGuard key and open connections end
- OpenVPN login: many wrong tries at once, or with many names from one address, are stopped
- Backup and CSV: a date like 20270101 is read correctly
- New, imported and restored SSH accounts open only when the guard rules are there
- UDP Custom: disconnect works for a phone that has been connected for days too
- A service can go back to a port that 443 mode uses as an extra one, like SSH WebSocket to 8880
- Restore: the panel keeps its link, port, login and domain. Subscription links with the panel port of the old server go on working
- OpenVPN login: many wrong tries do not hold up the users with the right password. A user with a random password, like the ones the panel makes, can not be locked out by the wrong tries of others
- A restore that is cut off, for example by a restart of the server, no longer leaves accounts locked
- DNS tunnels without a domain are not shown as stopped services any more
