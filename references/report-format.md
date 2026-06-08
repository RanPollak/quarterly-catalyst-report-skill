# Quarterly Report Format Reference

**Target:** Google Doc in Team Q Goals folder — max 2 pages, executive-readable.

**Doc name pattern:** `Catalyst Platform Q[N] [YEAR] — [3–5 word theme summary]`

---

## Document Structure

### Header Block (top of doc)
```
Catalyst Platform
Q[N] [YEAR] Quarterly Achievements

Period: [Month DD] – [Month DD, YYYY]
```

### Executive Summary
**Bullet list — NOT prose.** One bullet per strategic outcome + one for external visibility.

Format:
- **[Theme label]:** [specifics with numbers/links]
- **[Theme label]:** [specifics with numbers/links]
- **[Theme label]:** [specifics with numbers/links]
- **External visibility:** [blog posts count, demo count, events]

Example:
- **Automated OSS-to-AI onboarding:** Dev Preview pipeline through Phase 2, UBI images in Quay, POCExplorer Scout deployed (271 tests).
- **Federated AI validation lab:** Catalyst e2e lab at 1M+ requests, 0% failure at 1,500 concurrent users on 8×A100 GPUs.
- **Upstream ecosystem influence:** KServe fix unblocked Tesla's llm-d adoption, GIE embedding PR merged, Llama Stack PRs shipped, OpenClaw 98/99 red team score.
- **External visibility:** 4 Red Hat Developer blog posts, 5 video demos, KubeCon booth presentation.

---

### Section Template

**[Section Icon] [Section Title]**

- ✅ **[Deliverable name]** ([JIRA-KEY](link)) — [Owner] — [One-line outcome]
- 📹 **[Demo name]** — [link] — [One sentence on what it demonstrates]
- 📝 **[Article title]** — [link] — [One sentence impact]
- 🔄 **[In-flight item]** — [What milestone was reached]

---

### Full Report Template

```
Catalyst Platform
Q[N] [YEAR] Quarterly Achievements
[Date range]

──────────────────────────────────────
Executive Summary
──────────────────────────────────────
[3 sentences]

──────────────────────────────────────
📡 Demos & External Visibility
──────────────────────────────────────
[3–5 bullets with links]

──────────────────────────────────────
🔧 Dev Preview Pipeline
──────────────────────────────────────
[3–5 bullets: phases completed, AutoPOC, UBI images]

──────────────────────────────────────
🔍 POC Explorer
──────────────────────────────────────
[3–4 bullets: scout, portal, demos]

──────────────────────────────────────
⚡ GPU as a Service
──────────────────────────────────────
[2–4 bullets: upstream research, UI, Cloudability]

──────────────────────────────────────
🛡️ Security & AI Guardrails
──────────────────────────────────────
[2–3 bullets: red team, evaluations]

──────────────────────────────────────
🔬 Additional Highlights
──────────────────────────────────────
[1–3 bullets: anything notable not above]

──────────────────────────────────────
🔗 Links & References
──────────────────────────────────────
Jira Root: https://redhat.atlassian.net/browse/AIPCC-5516
Team Q Goals: https://drive.google.com/drive/folders/1b1600kPeiJY9NhR4VPFuJQ9TIfuB6UDq
Weekly Reports: [link to weekly reports folder]
[Other relevant links]
```

---

## Dos and Don'ts

✅ **Do:** Link every Jira key, article, video, and doc  
✅ **Do:** Name the owner for each shipped item  
✅ **Do:** Use `✅` for shipped, `📹` for video demo, `📝` for article, `🔄` for significant in-progress  
✅ **Do:** Trim bullets to their essence — one line each  
✅ **Do:** Save local markdown copy alongside the Google Doc  

❌ **Don't:** Exceed 2 pages — cut ruthlessly  
❌ **Don't:** List items with no milestone shipped (no activity ≠ achievement)  
❌ **Don't:** Use vague language ("working on", "explored") — say what was delivered  
❌ **Don't:** Include internal planning artifacts (meeting notes, backlog grooming)  
