### ReXUI v2.1.22

> 🚨 **Important update.** It closes security holes that are in v2.1.21 and older. Please update all your servers.

**🔒 Security**
- V2Ray users reach the internet only. More ways to the server's own programs and its private network are closed, also with a domain name. The same for UDP of SSH users.
- SSH users log in with their password only. A key left in an account does not work, so a new password really locks the old owner out. No file transfer, also when the server's own SSH settings would allow it.
- Guessing passwords with one name again and again is stopped too.
- The address that an app claims to have is believed only when your server uses a CDN, so the device limit can not be tricked with it.
- An ended account can not change its password on the customer page.
- An address of Cloudflare is never blocked by the device limit.

**👻 New: Rex Assistant**
- A small helper that floats around in the panel and answers your questions: who uses the CPU or the memory, who was online, when and from where, who uses torrents, who shares an account, what ends soon.
- **It works for you:** *make a v2ray user*, *ahmed add 20 gb*, *restart xray*. Nothing is changed before you tap Confirm.
- **It explains the panel:** *what is Reality*, *how do I set up the CDN*, *what should I improve*.
- Free, needs no key, and nothing leaves your server. Write in English, فارسی, Русский, 中文, العربية or Roman Urdu.
- **Your own AI, if you want:** add keys of Gemini, NVIDIA, Groq, OpenRouter, OpenAI, Claude, DeepSeek or any OpenAI-like service. The best model is picked for each question, and when one is busy the next one answers. Passwords, links, keys and IP addresses are never sent.
- Turn it on or off in **Settings → General → Rex Assistant**.

**🛠️ Fixes**
- Restore puts everything back by itself when it stops half way. Damaged or double values in a backup no longer come in, and you are told when Xray does not accept the restored settings.
- A damaged inbounds file no longer ends in an empty list: the last good copy is used.
- An update that is cut off leaves the old panel whole.
- Several SSH sessions of one phone count as one device.
- A long password is shown completely in the share picture.
- The CPU list never shows more than 100%, and the map no longer stops at an address without a full position.

Your users do not need to change anything: links, passwords and ports stay the same.

**Update:** panel → update banner → *Update now*, or on the server: `menu → 1 (Update) → 1`. Services restart, so connections can drop for a moment.
