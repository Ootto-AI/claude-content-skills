---
name: clone-yourself
description: >
  Make your AI double (your face and your voice) with the Ootto connector, then videos with you in them
  on a weekly plan, without filming each one. Claude checks the connector, asks for the right photos and
  video, shows you the double and plays the voice for your yes, then for every video says the price in
  credits and waits for your yes before anything is made or posted. Use when the user says "clone me",
  "make a clone of me", "make my AI double", "AI avatar of me", "put me in my videos without filming",
  or "videos of me on autopilot".
user-invokable: true
argument-hint: "[what your videos are about, or nothing to start]"
license: MIT
metadata:
  author: Ootto
  version: "1.0.0"
  category: content
---

# Clone Yourself - you in your videos, on autopilot

Connect Ootto to Claude once.
Claude makes your double, with your face and your voice.
Then it makes videos with you in them, every week, and you only say yes.

## Before you start: the cost, honestly

- This skill is open and free.
- Ootto is a paid product.
  The double is part of some Ootto plans, not all, and every video uses credits.
- Read the live prices at [ootto.ai/pricing](https://www.ootto.ai/pricing).
  Claude never quotes a price from memory: the price it says is the one Ootto gives it for that video, with your balance.

## The rules (always on)

- Only your own face and voice.
  Or an adult who has said yes and types the consent line themselves.
- Never a public figure, a celebrity, a child, or anyone who has not agreed.
- Realistic AI videos carry an AI label when posted.
  When Ootto posts or books a video of your double, Claude sets `ai_generated=true` on `reel_post` or `reel_schedule`.
  When you post it yourself on Instagram, turn on the AI label under Advanced settings.
- Nothing is made without your yes on the price.
  Nothing is posted without your yes, unless you have clearly told Claude to post without asking.
- Your double only says words you approved.

## Instructions

Run these steps in order. Use plain words with the person; never show them tool names, error codes or links meant for Claude.

### 1. Check the Ootto connector

Look for the Ootto tools (for example `whoami`). If you have them, call `whoami` and go on.
If not, stop and give these steps, then ask them to start a new chat when it is done:

1. Sign up at [ootto.ai](https://www.ootto.ai) and add your brand (your website, Instagram handle or one line about what you sell).
2. Optional: connect Instagram in Ootto, so it can post for you. Without it Ootto makes the videos but cannot post them.
3. Add the connector:
   - **claude.ai or Claude Desktop:** open Customize, then Connectors, press + Add and choose Add custom connector. Name it `Ootto`, paste `https://mcp.ootto.ai/mcp`, leave the advanced settings empty. Press Add, then Connect, sign in to Ootto and press Allow. There is no key to copy. Or use the one-click link on [ootto.ai/connect](https://www.ootto.ai/connect).
   - **Claude Code:** run `claude mcp add --transport http ootto https://mcp.ootto.ai/mcp`, then sign in when Claude Code asks.

If an Ootto tool answers that their plan does not include the double (`upgrade`), tell them its message exactly and point them to [ootto.ai/pricing](https://www.ootto.ai/pricing). Make nothing else in its place.

### 2. Ask for the right files

Call `persona_from_media` with no files: its reply has `recording_guide`. Give it to them word for word, with this:

- **One video of you talking to the camera, about 60 seconds, in one take.** Talk about your work in your own words, no script.
  Alone in the frame and in the room. A small, quiet room: no music, no TV, no echo, no other voices.
  Light in front of you (a window works), not behind you. Phone at eye level, about an arm's length away.
  Send the original file, not edited, no filter.
- **3 to 5 clear photos of you.** Front, a three-quarter turn, and one close-up of your face.
  The same day and the same light if you can. No filters, no beauty mode, no sunglasses, nobody else in them.

Upload: with file access (Claude Code), upload each file they name with `request_user_media_upload`, then `confirm_user_media`.
Without it (claude.ai), call `upload_media` so they pick the files themselves; if that does not show, send them to their library in the Ootto app.
A file with no clear face of them is refused with `tell_customer`: tell them that, and what to send instead.

### 3. Make the double and the voice: they see it, hear it, and say yes

1. Tell them making the double uses credits from their Ootto balance, and ask "Go ahead?". Only on their yes, call `persona_from_media` with their files.
   A reply with `need_credits` carries `say`: tell them exactly that.
2. Show the double: "This is your double. What should you wear?" Their own clothes, one of the `looks`, or their words. Make it again until they are happy.
3. When they approve it, ask them to type the consent line the tool returns, word for word. Only then call `persona_from_media` again with `consent=<their typed line>`. Never skip this.
4. The voice: from the same video, with `voice_set(voice='clone:<that video>', consent=true)` after they agree to the voice consent line. Or `voice_clone` if they would rather record just their voice.
5. Play it: `voice_preview`. Ask "Does this sound like you?". A voice that sounds wrong is a new recording (quieter room, closer to the phone), not a new picture.

No video is made until they have said yes to both the look and the voice.

### 4. Each video

1. **Idea.** Read `content_plan` first; else ask what the video is about.
2. **Script in their words.** Short lines, the way they talk in their video. Run [humanizer](../humanizer/SKILL.md) on it. They approve every line.
3. **Price before the storyboard.** The storyboard's start pictures use a few credits. Say so and wait for a yes.
4. **Storyboard.** `avatar_storyboard` with their double (`persona='me'`). Show them its `markdown`: every shot, every line, the text on screen.
5. **Price, then their yes.** Call `avatar_storyboard_approve` without confirming: it returns the cost line from the live price and their balance. Ask it word for word. A reply with `need_credits`: tell them its `say`.
6. **Made.** Only on their yes, approve with `customer_confirmed=true` and their words, then make exactly what was approved, as the reply's `next` says. Any change after that is a new storyboard and a new yes.

The finished video goes to their Ootto library as a draft.

### 5. Autopilot: a weekly plan

1. Agree the week once: how many videos, which days and times (their own time zone).
   `idea_schedule` can write fresh ideas every week.
2. Each week: one message with the week's ideas, scripts, storyboards and the total credits. Wait for their yes.
3. Make the approved videos (step 4), then book each with `reel_schedule` (with `ai_generated=true`) at their time and say back its `local_time`. This needs Instagram (or YouTube or TikTok) connected in Ootto; if it is not, tell them how from the reply.
4. Each Monday they say "plan my week" (or set a weekly reminder to). Each week still stops for their yes on the price.

Posting without asking only when they have clearly said so (for example "post them without asking me").
Write it down in their plan, and stop the moment they say otherwise.

## Pairs with

[virality](../virality/SKILL.md) for hooks that hold, [reel-scripter](../reel-scripter/SKILL.md) for the script, [humanizer](../humanizer/SKILL.md) so it sounds like them, [content-calendar](../content-calendar/SKILL.md) for the week.

---

Built by **[Ootto](https://www.ootto.ai)**, the AI autopilot that connects your tools once and runs the busywork for you. [Book a demo](https://www.ootto.ai)
