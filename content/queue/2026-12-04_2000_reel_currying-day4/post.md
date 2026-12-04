---
type: reel
slot: Fri 4 Dec 20:00 IST
topic: Function Currying — Day 4 (HOF series)
status: approved
media: exports/currying/currying_day4_v1_forest_120x_1080x1920.mp4
cover: exports/currying/currying_cover_1080x1920.png
approved_by_user: yes
approved_at: 2026-11-29 (user: "Yes, schedule it")
cloud: yes
video_url: https://github.com/Samkr8639/ig-media/releases/download/media/2026-12-04_2000_reel_currying-day4.mp4
cover_url: https://github.com/Samkr8639/ig-media/releases/download/media/2026-12-04_2000_reel_currying-day4_cover.jpg
container_id: 17994612359886375
container_ready_at: 2026-12-04T19:02+05:30
---

## Notes
Same mono-glass structure, palette forest #0C1A15 / paper #F2EFE6 / lime #C6F25A (gen_vid22.py). Ends on the quiz (follow card comes just before it, as recorded).
Quiz answer (pin next day): 24 — multiply(2) → a = 2, returns fn(b); (3) → b = 3, returns fn(c); (4) → c = 4, returns 2 * 3 * 4 = 24.

## Caption
Ek function ko multiple functions mein kaise convert karein? Isse kehte hain Function Currying.

add(a, b, c) → add(a)(b)(c): har call ek argument leta hai aur ek naya function return karta hai.
✅ add(2) → a = 2, return function(b)
✅ (3) → b = 3, return function(c)
✅ (4) → c = 4 → 2 + 3 + 4 = 9
Real-world: const tenPercentDiscount = applyDiscount(10) — discount ek baar set, phir kisi bhi price pe reuse (1000 → 900, 2000 → 1800).

Higher-Order Functions series — Day 4.

Quiz: multiply(2)(3)(4) ka output kya hoga? Sirf answer nahi — har call mein kya execute hota hai, wo bhi likhna.

Kisi dost ka JS interview aa raha hai? Usse bhejo — usko kaam aayega.
Save kar lo, aur follow karo — roz ek JavaScript concept.

## Hashtags
#javascript #currying #codinginterview #frontenddeveloper #webdevelopment

## Pinned comment
Output kya hai — aur har call mein kya return hota hai? Sahi explanation kal pin karunga.

## Alt text
Function currying in JavaScript explained in a forest-green glass design — add(a, b, c) vs add(2)(3)(4) step by step, a reusable 10% discount function, a series recap and a multiply quiz.
