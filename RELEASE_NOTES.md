### ReXUI v2.1.23

**👻 Rex Assistant knows your VPS now**
- Ask about the server itself: system, CPU, company, load, waiting system updates, and if the VPS company gives you less CPU than it should
- What fills the disk, which ports are open and which programs opened them, which programs run
- Who logged in to the server itself, and how many wrong passwords came
- Why a service stopped, in simple words, and what happened at a time: "why was the server slow at 2 am"
- It tells you when something new is on the server: a login account, a root key, a scheduled job or an open port
- How long the data of a user lasts, and whose data ends soon
- Ready messages for your customers in 7 languages, to copy or for WhatsApp. No password and no link in them
- It feels like a chat now: older questions and answers stay above
- It shows how to install the waiting system updates, with the command to copy
- It remembers the last 10 questions, and answers in the language of the question
- Notes: "remember that ahmed owes 20". They stay on your server and no AI sees them

**🔗 Subscription links with their own port**
- The links of users use port 2096 now. The panel port can change and the links stay the same, also after a backup and a new installation
- The old links go on working, nobody has to do anything. Only give new users the new link
- Only the page of a user opens on this port, never the panel
- Is the port closed in the firewall of your VPS company? The installer and an alert at the top of the panel say so, and the links use the panel port until it is open
- Another port, or the panel port again: Settings, Ports

**⚡ Performance modes**
- One download is up to 4 times as fast for a user far away, also in the Low ping mode, and the ping stays the same
- SSH on port 443: less data waits between the programs of the server, so a game or a page waits less behind a download
- Low ping: less traffic is lost on lines above 100 Mbps
- Under each mode you see what it does, its speed and its load
- See how many users your server can carry, worked out from its own CPU and traffic

**🔑 Your own AI**
- User names are hidden from the AI: it sees User1, User2. You still see the real names. There is a switch for it
- A slow AI goes to the back, a quick one answers first
- New company in the list: Grok (xAI)
- A clear warning about what free AI services may keep

**💾 Backup and restore**
- A backup holds the whole server now: users, inbounds, settings, ports, keys, 443 mode and the certificate
- DNS tunnel domains, the CDN domain and DuckDNS stay as they are on the server, a restore does not touch them
- New server or new installation? The restore asks if it takes the place of the old one. Say yes and the links of your users stay the same
- A certificate from a backup renews itself as soon as the domain points to the new server
- Without a certificate the links stay the same too, only the IP is new
- ECH and VLESS Encryption keys stay the same, and the firewall is opened for the restored inbounds
- After the restore the panel tells you what is left to do, like pointing the domain to the new IP
- The question before a restore shows the true number of inbounds, and what else changes
- Users who are not in the backup keep their inbounds
- When a part does not work, the panel and the menu say so
- One broken inbound in a backup does not stop the others
- WireGuard keys and addresses from a backup are checked

**🔒 Safer**
- SSH users can not open ports on the server
- When the SSH rule for users or a firewall rule can not be set, it is tried again and Server check shows it
- More private networks are closed for VPN users

**🛠️ Better**
- The panel needs about a third less memory and processor time when pages are opened
- "Set for port 443" is there for every inbound that can use port 443
- The user card shows 5 configs, the rest opens with one tap
- "This month" on the overview is not cut any more
- Buttons can not be pressed twice by mistake
- Arabic and Persian: the text of cards, tables and lists starts on the right side
- All new texts in 5 languages

Your users do not need to change anything: their links, passwords and ports go on working.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`. Services restart, so connections can drop for a moment.
