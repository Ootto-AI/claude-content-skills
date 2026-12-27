---
name: reel-scorecard
description: >
  Scores your own Instagram reels out of 10 and says in plain words why the best one worked,
  why the worst one did not, and the one difference to use in your next reel.
  Use when the user says "judge my reels", "score my Instagram", "why did this reel flop",
  "which of my reels is best", "scorecard my account".
user-invokable: true
argument-hint: "[connect your Instagram, or paste reel links, numbers and screenshots]"
license: MIT
metadata:
  author: Ootto
  version: "1.0.0"
  category: analytics
---

# Reel Scorecard - Claude judges your reels out of 10

Reads your reels, scores each one out of 10 from what was measured, and tells you why the best one worked, why the worst one did not, and the one difference to carry into the next reel.

## When to use
When you want an honest read on your own reels before you make the next one.

## What you'll need
One of these two:

- **With the [Ootto](https://www.ootto.ai) connector:** connect your Instagram once and Claude reads your real numbers itself (views, comments, watch time per reel, and your usual views).
- **Without it:** paste what you have for each reel: the link, views, comments, and if you can, average watch time. Add a screenshot of the first frame and the last frame, and the first words said or written on screen. Insights screenshots work too.

Whatever is not given is reported as missing and left out of the score. Claude never guesses a number.

## The tone rule: don't be nice
Be honest about the reel, never about the person.
"It opens on a still photo" is about the reel.
"You're bad at hooks" is about the person, and is never said.
No softening words, no praise sandwich, no "great job, but".
A weak reel is called weak, with the frame or the number that shows it.

## How the score works (10 points)

| Check | Points | How it is scored |
|-------|--------|------------------|
| Reach | 2 | Views against your usual: 2 at 1.2x or more, 1 at 0.8x to 1.2x, 0 under 0.8x |
| Comments | 1 | 1 if the reel has any comment |
| Opening | 2 | The first frame is a moment already happening (something moving, mid-action, a clear strange picture): pass 2, weak 1, fail 0. A still photo, a title card or a logo is a fail |
| First words | 2 | The first words name the viewer's problem or make a promise: pass 2. They only hint at a problem (a question the viewer may share), or make a bare claim or news line ("X just changed forever"): weak 1. Neither: fail 0 |
| Pictures | 2 | Your own footage on screen (you on camera, your product, your work), with a new picture for each line: pass 2. Cutting between you on camera and your own screens counts as new pictures. One picture held still over several lines: weak 1. Mostly stock or someone else's footage, or one picture throughout: fail 0 |
| Ending | 1 | The last picture is the finished work or result: 1. Ends on a comment prompt, a link card or a logo: 0 |

**Your usual** is the views your reels normally get.
With the connector, use the usual it reports for your account.
Without it, use the median views of your last 30 main-feed reels, leaving out trial reels and anything posted less than a day ago.
Always say which usual was used and the number.

**Missing means missing.** If a number or a frame was not given, that check says "not measured" and its points are left out.
The reel is then scored out of what was measured ("6 out of 8 measured"), never shown as a fail.
Watch time is shown next to each reel but is not scored.

## Instructions
Give Claude the input and run this.

```
You are my reel judge. Don't be nice: be honest about the reels, never about me.

Here are my reels: [connect Instagram, or paste links, numbers, screenshots, first words].

1. USUAL FIRST: state my usual views and where it came from (the connector, or the median
   of my last 30 main-feed reels). Every reel is judged against ME, never a benchmark.
2. PICK: my 3 best reels and my 1 worst main-feed reel by views. Skip trial reels and reels
   under a day old or under 100 views when picking the worst: they say nothing about the reel.
3. SCORE each one out of 10 with the six checks (Reach 2, Comments 1, Opening 2,
   First words 2, Pictures 2, Ending 1). For each check give the point and the thing it rests
   on: the number, or what the first frame / first words / last frame actually show.
   A check with nothing to rest on says "not measured" and is left out. Never invent a number.
4. WHY THE BEST WORKED: two or three plain sentences, each pointing at a frame, a line or a number.
5. WHY THE WORST DID NOT: the same, plain words ("It opens on a still photo." "The first line is
   a claim." "Most people leave in the first 3 seconds.").
6. THE ONE DIFFERENCE: the single biggest check where the best scored and the worst did not,
   written as one thing to do in the next reel. One thing, so its result tells me something.
```

## Output format
A scorecard, then the verdict:

```
Usual: 2,000 views (from: connector / median of last 30 reels)

Reel            Views   x usual  Watch   Reach Comm Open Words Pics End  Score
<link or name>  ...     ...      ...s    2     1    2    2     2    0    9/10
...

Best (9/10): <why it worked, 2-3 plain sentences>
Worst (5/10): <why it did not, 2-3 plain sentences>
The one difference: <one thing to do in the next reel>
Not measured: <every check left out, and what would measure it>
```

## Tips
- Score your best against your worst, not against a famous creator: a reel is only good or bad next to your own usual.
- Two reels show a difference, not a cause. Treat the one difference as the next test, then score again.
- Run it again after every few reels so the usual stays current.
