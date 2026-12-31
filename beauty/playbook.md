# Beautywali Didi — Growth Playbook
Last updated: 2026-12-31 (after Ep 06 v2 published)

## Audience (hypotheses unless marked [from comments])
- Core problems: hair fall, dandruff (worse in winter), tan, acne marks, ingredient confusion
- Frequent questions: "kya yeh roz laga sakte hain?", "kitna lagana hai?", oily vs dry skin fit
- Requested topics: none yet (no comment data pulled); Ep5 comment offers cracked heels vs men's skincare

## What's working (evidence)
- No metrics yet: Windsor reads paused since 2026-12-14, still paused 26 Dec (free plan, 4 accounts connected vs 1 allowed). 5 reels live — all patterns are hypotheses.
- Hooks: Ep1 benefit+question; Ep2 benefit+"sahi laga rahe ho?"; Ep3 myth-busting + open loop ("chautha Mummy wala"); Ep4 mistake-based + open loop ("chautha aapke lip balm ka"); Ep5 question-based + open loop ("chautha aapke shampoo ka")
- Topics/categories: skincare x2 → Ep3 haircare → Ep4 lips → Ep5 haircare/dandruff (next: makeup or men's grooming)
- Covers: topic-reveal scene
- CTAs: Save + follow in voice; comment question pinned

## Do more (hypotheses)
- Myth-busting "4 sach" format with a relatable Indian-household angle (Mummy/champi)
- One open loop in line 2, paid off by the last tip
- Topic-specific save/share CTA ("us dost ko bhejo jo…")
- Voice: TTSForFree Swara (hi-IN neural) is the default self-generated voice — one MP3 per line via MCP, cdn.ttsforfree.com downloads work from the cloud (30 Dec); ep06/audio_swara.py, tempo ~1.46 for ~34 s. Kokoro hf_beta is fallback only (Rakesh: robotic)
- Fallback voice: Kokoro hf_beta offline (ep04/tts.py, model speed 1.12, tempo 1.08); TTSForFree audio host is blocked in the cloud workspace
- Transcribe any AI voice before posting: "papdi" came out as "pappi", "soft" was mumbled; swap such words
- Using the previous reel's comment question to choose the next topic (Ep4 → Ep5 dandruff)
- Rakesh OK'd self-generated voice when he can't record (26 Dec): Kokoro hf_beta, model speed 1.12, tempo 1.18 ≈ 33 s for ~550 chars
- Avoid emoji in render.py text (Poppins draws boxes); write words instead
## Do less
- Repeating the same "sahi laga rahe ho?" hook wording two episodes running
- Same category 3x in a row
- Offline Kokoro voice as the main voice (Rakesh: robotic, mispronounces); beepy/quiet synth music bed

## Episode log (short)
| Ep | Topic | Hook style | CTA | Views | Saves | Shares | Follows | Note |
|----|-------|-----------|-----|-------|-------|--------|---------|------|
| 1 | Niacinamide | benefit+question | Save+Follow | n/a | n/a | n/a | n/a | metrics blocked |
| 2 | Sunscreen myths | benefit+question | Save+Follow | n/a | n/a | n/a | n/a | metrics blocked |
| 3 | Hair oiling myths | myth-bust + open loop | Save (agli champi se pehle) | — | — | — | — | published 15 Dec; TTSForFree Swara voice (1.38x, phrase-level caption sync) |
| 4 | Winter lip care | mistake-based + open loop | Save (poori sardi) | — | — | — | — | published 24 Dec; Kokoro hf_beta voice, 32 s |
| 5 | Dandruff vs dry scalp | question-based + open loop | Save (agli hair wash se pehle) | — | — | — | — | published 26 Dec; Kokoro hf_beta, 33 s; yeast-party joke |
| 6 | Kajal smudge-proof (makeup) | story-tease + open loop (#4 Mummy) | Save (agli party se pehle) + share to Mummy | — | — | — | — | published 31 Dec (v2): Swara voice 1.46x, 34 s; lo-fi bed seed 6/86 bpm, -14.5 LUFS gap; patterns: before-state split-screen frame 1, share-driven CTA; Windsor reads still paused |
