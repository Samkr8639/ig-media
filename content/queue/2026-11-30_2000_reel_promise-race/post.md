---
type: reel
slot: Mon 30 Nov 20:00 IST
topic: Promise.race
status: approved
media: exports/promise-race/promise_race_v1_devtools_120x_1080x1920.mp4
cover: exports/promise-race/promise_race_cover_1080x1920.png
approved_by_user: yes
approved_at: 2026-11-28 (user: "Okay, then do it. Go ahead.")
video_url: https://github.com/Samkr8639/ig-media/releases/download/media/2026-11-30_2000_reel_promise-race.mp4
cover_url: https://github.com/Samkr8639/ig-media/releases/download/media/2026-11-30_2000_reel_promise-race_cover.jpg
cloud: yes
container_id: 17993654480886375
container_ready_at: 2026-11-30T19:02+05:30
---

## Notes
Browser + DevTools look. Story teasers 08:30 + 19:30: "API 10 s le rahi hai — 5 s ka timeout kaise lagaoge?"

## Caption
JavaScript Promise.race() — API 10 second le rahi hai… user wait karega? 😬

Promise.race() us promise ke saath settle hota hai jo SABSE PEHLE finish ho — fulfilled ya rejected.
fetch() ko 5 second ke timeout promise ke against race karao:
✅ API time pe aayi → .then() ko data milta hai
❌ API slow → .catch() ko "Request Timed Out!"
⚠️ race() losing request ko cancel NAHI karta — real cancel ke liye AbortController.

Quiz: p1 → resolve "A" (3s), p2 → reject "B" (1s), p3 → resolve "C" (2s)
Promise.race() kya print karega — A, B ya C? Aur .then() chalega ya .catch()? Comment karo 👇

Is reel ko us dost ko bhejo jo har API call pe loader ghoomta chhod deta hai.
Save kar lo next JS interview ke liye, aur follow karo — roz ek JavaScript concept.

## Hashtags
#javascript #promises #asyncjavascript #codinginterview #webdevelopment

## Pinned comment
Quiz: A, B ya C — aur .then() ya .catch()? Sahi answer kal pin karunga.

## Alt text
JavaScript Promise.race() interview question — racing fetch against a 5 second timeout, shown in the browser Network and Console tabs.
