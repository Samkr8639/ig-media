---
type: reel
slot: Thu 3 Dec 20:00 IST
topic: reduce() Day 3 (HOF series finale)
status: approved
media: exports/array-reduce/array_reduce_day3_v1_navy_120x_1080x1920.mp4
cover: exports/array-reduce/array_reduce_cover_1080x1920.png
approved_by_user: yes
approved_at: 2026-11-29 (user: "Yes, schedule both")
cloud: yes
video_url: https://github.com/Samkr8639/ig-media/releases/download/media/2026-12-03_2000_reel_reduce-day3.mp4
cover_url: https://github.com/Samkr8639/ig-media/releases/download/media/2026-12-03_2000_reel_reduce-day3_cover.jpg
container_id: 17994378458886375
container_ready_at: 2026-12-03T19:02+05:30
---

## Notes
Same mono-glass structure as filter(), new palette navy #0B1220 / ivory #F4EFE6 / amber #F5B544 (gen_vid21.py). Higher-Order Functions series Day 3 (finale) → the map/filter/reduce carousel (content/queue/2026-12-04_0830_carousel_hof-interview-qs) is scheduled right after this reel is pushed.
Quiz answer (pin next day): 55 — no initial value, so acc starts at 5: 5 + 10*2 = 25, 25 + 15*2 = 55 (not 60).

## Caption
map() transform karta hai, filter() select karta hai… toh reduce() kya karta hai?

reduce() poore array ko EK result mein badal deta hai — callback ka return value next iteration ka accumulator ban jaata hai.
✅ acc = ab tak ka result, curr = current element
✅ [200, 500, 300, 100] → 0 → 200 → 700 → 1000 → 1100
✅ initial value nahi diya → first element hi accumulator, loop 2nd element se
⚠️ empty array + no initial value → TypeError. Isliye initial value hamesha do.
reduce() sirf numbers ke liye nahi — arrays aur objects bhi bana sakta hai.

Higher-Order Functions series — Day 3 (map → filter → reduce complete).

Quiz: [5, 10, 15].reduce((acc, curr) => acc + curr * 2) ka output kya hoga? Har iteration pe acc ki value bhi likhna.

Is reel ko us dost ko bhejo jiska JS interview aa raha hai — usko kaam aayega.
Save kar lo, aur follow karo — roz ek JavaScript concept.

## Hashtags
#javascript #arraymethods #codinginterview #frontenddeveloper #webdevelopment

## Pinned comment
Output kya hai — aur har iteration pe acc kya hoga? Hint: initial value nahi diya gaya. Sahi answer kal pin karunga.

## Alt text
JavaScript reduce() explained in a navy and ivory glass design — monthly expenses example, acc and curr, the accumulator counting 0 to 1100, initial-value interview point, map/filter/reduce recap and a quiz.
