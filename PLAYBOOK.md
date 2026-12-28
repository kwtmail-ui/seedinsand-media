# Daily social playbook: Seed in Sand | بذرة في الرمال

> **Scope change (owner, 2026-12-24): TikTok and YouTube only.** Instagram is now handled by someone else (Muse). This overrides anything below that mentions Instagram.
> - Make **one reel a day**, scheduled for 18:00 Kuwait time on **tiktok and youtube only**. No image post, no carousel, no story: skip steps "Post" and 9.
> - Never schedule, publish or change anything on Instagram, even when it is connected in Metricool. `providers` must never contain instagram. Reading Instagram to avoid repeating a topic is fine.
> - Write captions for TikTok and YouTube: no "link in bio", no Instagram wording. YouTube gets its own title and may have a longer description with seedinsand.com.
> - **Metricool free plan: 20 published posts per calendar month, one per network, so one reel on two networks uses 2.** The limit was reached on 2026-12-23 and resets on the 1st. Before scheduling, look for "You have reached your Metricool account limit" on this month's recent posts. If it is there, still build, push and log the reel, do not schedule it, and send the owner the links and captions to upload by hand.
> - **vidIQ (connected 2026-12-24)** can schedule to TikTok and YouTube at no credit cost. Being tested with the 2026-12-24 reel. Check `log.json` notes and `vidiq_social_post_list` as well as Metricool to see what is already scheduled. Do not publish through vidIQ in a daily run until this note says the owner agreed to it.
> - Photo carousels for TikTok: `make_photo_carousel.py` (1080x1920, big kit photo + colour panel), only when the owner asks. YouTube can't take them. The owner prefers real-looking photos to drawn animation (2026-12-24).
> - **Until the Metricool limit resets on 2027-01-01 (owner, 2026-12-28):** the owner uploads by hand, at its time, every reel handed over to him. Count each handed-over reel as out (do not reuse it or ask him to confirm it). Daily runs keep building the reel, pushing it, logging it as handed over, and sending him the links, the TikTok caption and the YouTube title and description. From 2027-01-01, schedule in Metricool again.
> - Reels made but not yet out on TikTok/YouTube: none (drainage, aloe-pups, ac-indoor, myth-sugar and grow-mint are out; owner, 2026-12-28). (`plants-peace` was cancelled by the owner on 2026-12-24 and `lesson-radish` was turned down: do not use them unless he asks.)

Every day: one image post (Instagram) and one reel (Instagram Reel + TikTok + YouTube Short), scheduled for **18:00 Kuwait time**, plus one Instagram story at **14:00** that teases the evening reel. (Metricool's best-time data, 2026-12-19: 10:00 is the strongest slot, 18:00 second; 20:00 is weak. Review after two weeks of real numbers.)
Posts publish automatically (`autoPublish: true`). The owner chose this on 2026-12-19 because manual publishing only sends a reminder to the Metricool app, which he wasn't receiving. The run finishes hours before the first item goes out, and the final report lets him delete anything in Metricool before its time.

## About the brand
- Seed in Sand (seedinsand.com) is a marketplace for Kuwait's plant nurseries, not launched yet (launch planned around Feb 2027). Buyers compare nurseries, order plants, pots and supplies; the nursery delivers.
- Voice: warm, practical, Kuwaiti-friendly Arabic first (light Gulf words are fine), short English line under it.
- Palette: cream #FFF1DA, surface #FFF8EC, sand #E9CB8D, peach #F7BD8D, terracotta #9E5835, deep sage #46482F, text #33352A, mauve #8B5D63.
- Font: Almarai (OFL, in kit/fonts). Never use other fonts.

## Accounts
- Metricool brand blogId **8893774**, timezone **Asia/Kuwait**. Networks we post to: tiktok, youtube (instagram belongs to Muse).
- Windsor.ai connector `instagram` can list Instagram media (last 29 days only on the trial).

## Steps
1. **Already done today?** Call Metricool `getScheduledPosts` (blogId 8893774, timezone Asia/Kuwait) for today 00:00 to tomorrow 23:59. If today's post, reel or story already exists, do not make that one again; make only what is missing and report the rest.
2. **Check history so nothing repeats:**
   - `log.json` in this repo (every post we made).
   - Metricool `getScheduledPosts` for the last 60 days (published posts are returned too).
   - Windsor `get_data`, connector `instagram`, fields media_caption, media_type, timestamp, media_permalink, date_preset `last_29dT` (catches posts the owner made himself).
   Note every topic, message and photo used. The owner also posts himself (Instagram, TikTok, X, YouTube), so respect what you see there.
3. **Friday lesson:** if today is Friday, the reel is a "Lesson of the week" from `topics.md` (the post is any other topic). If Friday was missed, do the lesson on the next day.
4. **Pick two different topics** from `topics.md` that are not in the last 60 days, preferring ones that fit this month. Vary the format from yesterday (list, single tip, plant of the week, myth vs fact, then/now, quiz). Do not reuse a photo that was used in the last 7 days unless unavoidable.
5. **Check facts:** run a quick web search for every plant fact or number you use. If a source doesn't confirm it, drop the claim.
6. **Build** (in this repo's folder):
   - Post: write `specs/YYYY-MM-DD/post.json` and run `python3 make_post.py specs/YYYY-MM-DD/post.json media/YYYY-MM-DD/post.jpg`.
     Spec keys: `eyebrow`, `title`, `en`, either `items` (up to 6, each `ar`, `sub`, `en`) or `photo` (a file in kit/photos) with `body`, and `note`. The script prints OVERFLOW if text doesn't fit: shorten it and render again.
   - Reel: write `specs/YYYY-MM-DD/reel.json` and run `python3 make_reel.py specs/YYYY-MM-DD/reel.json media/YYYY-MM-DD/reel.mp4`.
     **Hook in the first 3 seconds (owner, 2026-12-22, from Instagram's reel best practices):** the first scene must stop the scroll with something surprising, funny or relatable (a surprising fact, a familiar mistake, a "you do this too?" moment, a bold claim the reel then proves), not a plain topic title or a generic question. Keep scene 1 at 3 seconds or less, with a short, punchy Arabic line, and keep the payoff for the end so people watch to the last scene.
     Scenes: 2 to 4. Photo scenes `{"photo","tag"?, "ar","en","dur","size"?}`; design scenes without a photo `{"big"? (an emoji or number), "ar","en","dur","bg"?}`. End card `{"ar","en"}`. Keep it 8 to 16 seconds and keep each Arabic line short.
   - Carousel (optional, only when the owner asks for one): write `specs/YYYY-MM-DD/carousel.json` and run `python3 make_carousel.py specs/YYYY-MM-DD/carousel.json media/YYYY-MM-DD/carousel` (slides `cover`, `item` with `big`/`ar`/`sub`/`en`, `end`; 1080x1350 JPEGs `slide_N.jpg`). Schedule the slides in order as `media`. First used 2026-12-22.
   - **Cover (required for every reel):** run `python3 make_cover.py media/YYYY-MM-DD/reel.mp4 <second> "<Arabic title>" "<English line>" media/YYYY-MM-DD/reel_cover.jpg`, picking a second where the picture is clear (never a black, blank or faded frame). The owner asked on 2026-12-20 that no reel ever goes out without a cover. Pass its raw link as `videoThumbnailUrl` when scheduling.
   - Look at the result before scheduling: open post.jpg, and grab 3 frames of the reel with ffmpeg (`-ss` before `-i`) and look at them. Fix overlaps, cut-off text, wrong direction.
   - **Kuwaiti dialect check (required, owner, 2026-12-22):** before uploading, reread every Arabic line (post, reel, cover, story, captions, titles) against the "Kuwaiti dialect" section below. Check that it sounds like a Kuwaiti speaking, that pronouns match the subject, and that ة is not written as ه. If you are unsure of a phrase, use a simpler one you are sure of. Published pictures can't be edited, so catch it here.
7. **Upload**: `git add` the media, specs and log, commit ("Daily YYYY-MM-DD: <topics>") and `git push`. Public links:
   `https://raw.githubusercontent.com/kwtmail-ui/seedinsand-media/main/media/YYYY-MM-DD/post.jpg` and `.../reel.mp4`. Wait ~30 s after pushing, then schedule.
8. **Schedule in Metricool** with `createScheduledPost`, date today 18:00 +03:00, `publicationDate {"dateTime":"YYYY-MM-DDT18:00:00","timezone":"Asia/Kuwait"}`, `autoPublish: true`, `draft: false`:
   - Post: providers `[{"network":"instagram"}]`, `instagramData {"type":"POST","isAiGenerated":<true if a kit photo is used>}`, media the post link.
   - Reel: providers instagram, tiktok, youtube; `videoThumbnailUrl` = the cover's raw link; `instagramData {"type":"REEL","showReelOnFeed":true,"isAiGenerated":<...>}`, `tiktokData {"privacyOption":"PUBLIC_TO_EVERYONE","title":"<short Arabic title>","commercialContentOwnBrand":true,"isAigc":<...>}`, `youtubeData {"title":"<Arabic title> | Seed in Sand","type":"short","privacy":"public","madeForKids":false,"isAiGeneratedContent":<...>,"tags":[...]}`.
   - Captions: Arabic first (2 to 4 short lines), then a short English version, then 5 to 7 hashtags such as #بذرة_في_الرمال #مشاتل_الكويت #نباتات #زراعة #الكويت #SeedInSand #KuwaitPlants. End with "🔗 الرابط في البايو / Link in bio" only when it fits.
   - If the time is already past 18:00 when you run, schedule for tomorrow 18:00 and say so.
   - If a network is rejected, schedule the others and report the error.
   - YouTube's "Could not upload video thumbnail" warning is expected (custom Shorts covers need a verified channel). If the Short itself published, don't report it as a failure (owner, 2026-12-21).
9. **Story** (Instagram only, 1080x1920): write `specs/YYYY-MM-DD/story.json` and run `python3 make_story.py specs/YYYY-MM-DD/story.json media/YYYY-MM-DD/story.jpg`.
   Spec keys: `pill` (e.g. "الليلة الساعة ٨"), `title` (a hook for tonight's reel, a question works well), `en`, then either `photo` (kit/photos) or up to 4 short `points`, and `time_ar`/`time_en`. It must tease tonight's reel without giving the whole answer, and must not repeat the reel's opening text word for word. Vary it: some days a teaser, some days a quick question or this-or-that.
   Look at it, push it, and schedule with `createScheduledPost` at today 14:00 (if 14:00 has passed, one hour from now), providers instagram, `instagramData {"type":"STORY","isAiGenerated":<true if a kit photo is used>}`, no `text`, `autoPublish: true`.
10. **Log**: append the post, reel and story entries (kind post, reel, story) to `log.json` (date, kind, topic id, title, photos), commit and push.
11. **Report** in a few lines: the topics, the captions, the plannerUrl links, and anything that failed.

## Kuwaiti dialect (owner's corrections; add each new one here)
- «منو يدير **باله** على نباتاتك؟», not «يدير بالك». The pronoun follows the person doing the caring: هو يدير باله، هي تدير بالها، إنت دير بالك.
- «كل ورقة **تسولف** عن وقتك», not «تحكي». Prefer everyday Kuwaiti words to standard or other-dialect ones.
- «اللي يصرّف **صج**», not «صدق» (owner, 2026-12-25).
- Drainage: «**فتحات صغيرة** تحت الأصيص», not «فتحة» (owner, 2026-12-25). A pot has several small holes.
- Spelling: «النبتة»، «بذرة»، «ورقة» with ة, even when the owner's draft has ه.

## Rules
- Kit photos are AI-generated or stock images supplied by the owner: set the AI flags to true whenever one is used. Pure design graphics: false.
- Never invent customer reviews, testimonials, nursery names, prices or launch dates. Never name a real nursery or person without consent.
- No pesticide or chemical dosing advice: point people to a licensed nursery.
- No images from the web. Only kit/photos, kit/pots, or designs made by the scripts.
- Never delete or edit anything already published. Never publish immediately: always schedule at the set times (14:00 story, 18:00 post and reel) so the owner has time to stop anything.
- Keep the repo tidy: one folder per day under media/ and specs/.

- **Brand character (owner, 2026-12-22):** Aziz (عزيز), the boy in `kit/characters/aziz/`, is the face of the coming short videos. Read its README before making any AI video and keep his look the same. Daily runs may use his reference pictures as photo scenes in reels or stories (AI flags true), but must not spend vidIQ credits without the owner's yes.
- Special reels the owner asks for (for example ink-plant reels made from his own phone clips) may be scheduled at 10:00 on another day. Check log.json so the daily reel doesn't clash with one on the same topic.
