# 📰 GL.iNet admits using reverse shells on routers during breach response

![pillar](https://img.shields.io/badge/pillar-Data%20security-34d399) ![score](https://img.shields.io/badge/trend%20score-3.1-22d3ee) ![status](https://img.shields.io/badge/status-to%20write-fbbf24)

## 📋 Meta

| Field | Value |
|---|---|
| 📆 Found | 2026-12-06 (rank #5) |
| 🧱 Pillar | Data security |
| 📈 Why trending | Covered by 1 source in the last 36 hours: BleepingComputer. |

## 🖼️ Image

![post image](image.png)

> [!NOTE]
> A story card made from the news item, rendered by the **LinkedIn - render images** Action a minute after this commit. For a custom image, replace `image.json` with the IMAGE JSON Claude gives you. Review page: https://amolsp777.github.io/apshellupdate/linkedin/2026-12-06/05_gl-inet-admits-using-reverse-shells-on/

## 📰 The story

> GL.iNet has confirmed it initiated reverse-shell connections to customer routers while responding to a November security breach, using an IP address security researchers had previously flagged as suspicious. [...]

## 🔗 Sources

- [bleepingcomputer.com](https://www.bleepingcomputer.com/news/security/glinet-admits-using-reverse-shells-on-routers-during-breach-response/)

## ✍️ Write it with Claude

1. Copy the prompt below into [claude.ai](https://claude.ai/new). Your subscription covers it; no API key needed.
2. Claude replies with the post, the first comment, facts to check and an image JSON.
3. **Image (optional):** open `image.json` in this folder on GitHub, replace its content with the IMAGE JSON and commit. The Action re-renders `image.png` in about a minute.

```text
I'm an Infrastructure Engineer and I post about InfraSec, data security, DevOps and cloud on LinkedIn. Help me write one post about the story below. I want to come across as a practical engineer who explains what a story means for people running real infrastructure, and what to do about it this week.

<story>
Title: GL.iNet admits using reverse shells on routers during breach response
Pillar: Data security
Summary: GL.iNet has confirmed it initiated reverse-shell connections to customer routers while responding to a November security breach, using an IP address security researchers had previously flagged as suspicious. [...]
Sources:
- https://www.bleepingcomputer.com/news/security/glinet-admits-using-reverse-shells-on-routers-during-breach-response/
</story>

Open the source links and read them first. Use only facts you can confirm there: don't invent numbers, CVE ids, versions, dates or names. If something is unclear, leave it out and tell me what to check.

Post rules (plain text for LinkedIn: no Markdown, no bold, no links in the post; 1,300-1,700 characters):
1. A 1-2 line hook with one emoji, then a blank line.
2. What happened, in 2-4 short lines.
3. Why it matters for people who run infrastructure: the lesson, not the news.
4. "🪜 What I'd do this week:" then 3-5 concrete steps on their own lines, starting with 1️⃣ 2️⃣ 3️⃣ 4️⃣ 5️⃣.
5. "✅ Quick check" and one question readers can answer about their own environment in under a minute.
6. "💡 " and a one or two line takeaway.
7. "👉 " and a question that invites comments.
8. A last line with 3-5 hashtags.
Voice: first person, calm, practical, a little dry. Short lines, blank lines between blocks. No hype words, no fear-mongering. Never mention an employer, customers, real IPs or hostnames (use example.com / 203.0.113.10 if needed).

Reply with exactly four parts:

1. POST: the post text, ready to paste.
2. FIRST COMMENT: "Sources:" then one line per source as "• <title> – <url>".
3. CHECK: the 2-4 facts I should double-check before posting.
4. IMAGE JSON: one JSON code block for my image generator. Pick the layout that fits the story best:
   - "hero_number": one striking value in big_value (max 10 chars) + big_label (max 50) + exactly 4 items (label max 30, detail max 55)
   - "checklist": big_label = heading (max 30) + 4-6 items (label max 40, detail max 70)
   - "versus": left_title / right_title (max 22) + 3-5 left_items and the same number of right_items (max 45 each)
   - "flow": 3-5 ordered steps as items (label max 40, detail max 70)
   - "timeline": 3-5 items where label is a short date like "19 Nov" (max 8) and detail is the event (max 75); optional big_value + big_label
   Every layout also needs: tag (e.g. "DATA SECURITY · TRENDING", max 32), title_line1 and title_line2 (max 22 each; line 2 is the punchline), subtitle (max 70), takeaway (max 65). Unused fields are "" or [].
   Use exactly these keys:
   {"layout": "", "pillar": "Data security", "tag": "", "title_line1": "", "title_line2": "", "subtitle": "", "big_value": "", "big_label": "", "items": [{"label": "", "detail": ""}], "left_title": "", "left_items": [], "right_title": "", "right_items": [], "takeaway": ""}
```

## ✅ Before you post

- [ ] Every fact checked against the sources
- [ ] Image text matches the final post
- [ ] No employer, customer or internal details
- [ ] Links go in the first comment, not the post
- [ ] Reply to comments in the first hour
