# kaapa on Instagram and Facebook

Rule from Oskars (29 Dec 2026): several good posts every day, unique, not monotonous, about all four sections (clothing, electronics, tyres, beauty), never slop. Since 30 December also on TikTok and YouTube.

## The bar since 30 December 2026: Blender studio (blend/)
Oskars, 30 Dec: "they must look of the highest quality, same with posts, spotless". Everything new is path-traced in Blender (`pip install bpy==5.3.1 pillow numpy scipy`, Python 3.13). The older three.js and SVG films are the past; do not go back to them for a main post.

- `blend/kit.py` helpers, `blend/clay.py` clay puppets, one file per piece: `s_NAME.py` with `scene()` and `frame(t)`. `sounds.py NAME` writes the sound plan from the same curves that move the picture, `foley.py` turns it into sound.
- Look first, small: `WH=450x800 SPP=16 BLUR=0 TILE=4x python3 run.py NAME strip 1.0 3.2 7.5` (one contact sheet, /tmp/strip.jpg), then `python3 run.py NAME draft [from,to]` (small moving preview), then the full render.
- Stills: `python3 run.py NAME still 0` (1080x1350, 5 to 6 minutes here), `grade.py NAME`, text on top with posts/macro.html or, for named parts, posts/callouts.html (?d=JSON: words left and right, thin lines to the part). Type: Unbounded 800 for the headline, Inter Tight 600 for the rest, two sizes, no boxes, no shadows behind text.
- Films: workflow "kaapa film" (`gh api -X POST repos/maliskoo/kaapa-lv/actions/workflows/films.yml/dispatches -f ref=main -f 'inputs[scenes]=["bench","knit"]'`, five parts each, scenes one after another), frames come back as artifacts for 3 days. A frame takes 2 to 3 minutes, so a 15-second film is about 15 machine hours. **Prices come first:** never start a film while "kaapa daily prices" is waiting or running, one run at a time, never more than five machines. GitHub gives this account about 20 machines at once: on 30 Dec two films side by side filled them and the site's own publishing waited 25 minutes. (A price run that shows "pending" is usually only waiting for the previous price run to finish.)
- What made these look real: true sizes and proportions, how the thing is actually built (teeth, spring, stitches, folds), uneven surfaces (roughness noise, dust in the corners, finger marks in clay), one strong side light, shallow focus, movement blur, a plain background.
- Traps met: surfaces lying exactly in one plane flicker black (shift one by 0.03); cloth that folds under itself needs its edge handled by grid position, not by coordinate; AgX washes out strong yellow and blue (grade.py puts it back); fair swept-back hair with a red scarf looked like a politician.

Look at close shots at full size before rendering: a fine groove on the ball in the sequins film read as a scratch and had to be rendered again.

Pieces so far: stitch (sewing machine), sequin (two-colour sequins), snap (snap button), ice (studded tyre from under the ice), tilt (motion sensor in a phone), lipstick (spiral in the case), perfume (pump cut open), bench (clay, three prices), zipper (jacket zip from inside), key (keyboard switch), knit (ladder in a jumper, crochet hook), valve (tyre valve and pump), velcro (hooks and loops), stills battery (AA cut open), tyre (peeled into layers), dot (tyre date), steps (one drive, three prices), jeans (W32 L34), adapter (charger label), pile (one pair of jeans, five shops).
Also made: stills tags, phone, fibres, puffer, sole, scale, thermos; films usbc, stitch, lock, flap, escalator, coin.
Added 30 Dec, evening: still denier (tights under a magnifier, 20, 40 and 80 DEN).
Not allowed: the wash-care symbols from clothing labels (tub, iron, triangle). GINETEX holds them as trademarks and with copyright and asks for a licence.
Ideas not made yet: small pocket in jeans and the pocket watch, rubber hairs on a new tyre, barcode as a price chart, winter sipes closing on ice, washing machine and the sock, earbud taken apart, dress on five hangers.

## Formats that work (he said so)
1. **3D films without words** (posts/*-film.html, "what really happens inside"): one surprising physical fact, shown, never told. No voice, no captions, no music bed. Only sounds that belong to things in the picture.
2. **Clay stop-motion films** in the quality of blend/s_bench.py (he saw it on 30 Dec: "looks good - if like that - you can make these cartoons - this is good practise"). Drawn cartoons, comics and the old drawn cast stay out ("compared to other posts, these look really bad"). The main dish is still one high-quality 3D film a day and one 3D picture that explains something (he named the battery cutaway himself).
3. Graphics and carousels: one idea, one strong picture.
No two neighbours in the grid may share a background colour or a format.

## Not slop: checks before anything is scheduled (posts, site, e-mail, reports)
Text
- No "ne X, bet Y" / "nevis X, bet Y" contrast sentences, no lists of exactly three, no line-by-line staccato, no question glued to the end with a pointing finger, no "Saglabā, noderēs", no "Pazīstami?".
- At most one emoji in a caption, most captions none. Two or three hashtags. No em-dashes.
- One to three plain sentences that a person would send to a friend, with something concrete in them (a price and its date, a place, a number with a source). If the caption could sit under another brand's post, rewrite it.
- Every caption opens differently from the previous five. Read log.json first.
- Latvian must sound spoken. When unsure of a phrase, use a simpler one.
- **Caption rule (Oskars, 30 Dec): normal, understandable Latvian, checked with software before anything is scheduled.** All captions live in `captions.json`. Write there, run `python3 lv.py` (spelling, Cyrillic letters, long sentences), then translate the text back in translate.google.com: if the meaning does not come back right, rewrite it plainer. Words on pictures go through the same check.
- Two posts about the same model in one week need the model number in the caption, otherwise the prices look like a contradiction.
- A price that will be drawn is first looked at in both shops' pages the same day: shop-wide sales start at noon (About You, 30 Dec).
Picture and film
- Real proportions, real materials, contact shadows, things have weight. Nothing floats, melts or glows without a reason. No gradient backgrounds as decoration, no glass cards, no sparkles, no stock faces, no photorealistic people.
- Look at every film frame by frame (strip.sh) and at full size before it goes out: cut-off heads, text touching edges, objects passing through each other, dead time over 2 seconds.
- Silent test: someone who sees it without sound or caption must be able to say what happened.
- No AI voice. **Sound rule (Oskars, 30 Dec): realistic, never loud or annoying.** Only recordings of the real thing: `sfx/real` (cut from FSD50K, CC0 clips only, list in sfx/LICENSE.txt), Kenney foley and Wikimedia CC0. No synthetic clicks, plucks or beeps; the only made sounds left are quiet room air and a phone's buzz. In `sounds.py` levels are written out (`"abs": True`, RMS `r`), a whole film sits near -30 LUFS, sewing machine near -27. `grain` stretches a recording to follow a movement. New clips: huggingface.co/datasets/Fhrozen/FSD50k, check the licence field is publicdomain/zero. Never fetch from sites that ask scripts not to (bigsoundbank.com does). `blend/resound.sh SCENE` puts new sound on a finished film. **Living beings are heard (Oskars, 30 Dec):** a film with people or animals gets their own small sounds (a gasp, a sigh, a chuckle, a bark, a purr), real recordings, never words, one or two a shot, no louder than the things around them. Clips: man-*, woman-*, dog-*, cat-* in sfx/real.
Account
- Only own work. Never repost, never copy another creator's film, never a brand's photos.
- Skip a slot rather than post filler. Never the paid Boost.
- Facts need a source; prices need shop and date; drawn products are called drawn.

Why: readers name these as AI signs (Wikipedia "Signs of AI writing": negative parallelism, rule of three, em-dashes; pointing-finger questions and emoji rows in feeds), and since 30 April 2026 Instagram stops recommending accounts that mainly post unoriginal photos, carousels or reels.

## Tools here
- `render.py` (one frame or a film from posts/*.html), `strip.sh` (key frames side by side), `film.sh NAME SECONDS OUT.mp4 COVERSECOND` (full film with scene sounds and a cover frame), `foley.py` + data/NAME-sound.json (sounds), `lib3d.js` (three.js stage, tyre), `people.js` (cast, picture bubbles, price phone), `caps.js`/`voice.py` (captions and Latvian voice: tried, Oskars does not want them).
- First run in a new clone: `cd social && npm i && pip install playwright scipy numpy` and Chrome at /usr/bin/google-chrome. A 20 s 3D film takes about 10 minutes to render on 2 cores: preview with strip.sh first, render once.
- Level to reach: blend/s_battery.py, s_tyre.py, s_dot.py, s_jeans.py (pictures), s_key.py, s_zipper.py, s_velcro.py (films). The posts/*.html films and comics are retired.

## What people watch (Instagram, 30 Dec)
Tyre valve cut open 1350 views in two hours, keyboard switch 156, sewing machine 148, knitting repair 23; pictures 1 to 7. So: films that look inside an everyday thing, one mechanism, no words, something satisfying to see in the first second. Pictures only to keep the profile varied.

## Films drawn by the browser (WebGL)
posts/NAME-film.html has `window.ready` and `window.seek(t)`; every frame is drawn from t, so parts can be made in any order (the cloth films dress and rail must be stepped in order). 1080x1920, 25 pictures a second, 12 to 14 s, 2 to 8 s a picture on two cores: a film in 10 to 25 minutes instead of hours on the farm. Sound: recordings in sfx/real plus a small script in blend/*_sound.py when the film changes speed, plan in data/NAME-sound.json, about -30 LUFS. Under 3.8 MB for the upload: two passes at 2100 to 2300 kbit/s.

## Scheduling (Oskars' Chrome, Meta Business Suite, page Kaapa + kaapa_latvia)
Ids: asset_id=1425989053939196, business_id=1186694733898536. Copy finished files to the session's home folder for upload.
- **Picture or carousel**: open /latest/composer?asset_id=..&business_id=.., wait 8 s, run meta.js, click "Add photo/video" (147,238), `find` "kaapa file input", `file_upload`. Then `ced().focus()`, type the caption, blur, click `input[aria-label="Set date and time"]`, `kf('input[placeholder="gggg.mm.dd"]',0)` + ctrl+a + type 2027.01.09 + Tab, `kf('input[role=spinbutton]',0)` type hour, `,1)` minutes; the same with index 1 and 2,3 for Instagram; screenshot; `sav(...)`. A window "Your post is scheduled" follows: "Maybe later", never "Boost".
- **Film**: /latest/reels_composer?asset_id=..&business_id=.., meta.js, "Pievienot video" (356,282), upload, wait 9 s, caption box (540,528), "Tālāk" (1273,650) twice, "Ieplānot" (422,160), same date fields, "Ieplānot" (1266,650). **Click into the caption box with the mouse after the upload is at 100 %, type, read `ced().innerText` back.** Focusing it from a script looks fine and is lost (30 Dec: six reels were planned without a caption, Oskars noticed). **After every planned reel open /latest/posts/scheduled_posts, Post type = Reels, and look for "Tavs rullītis": that means no caption.** Mend it with "..." > Pārvaldīt ierakstu > Rediģēt. "Failed to publish" can stand there for some minutes while a reel is going out: look in Published before doing anything.
- **TikTok** (@kaapa_latvia): two or three a day, spread out, planned with Schedule (Oskars allowed the storing of planned videos, 30 Dec 22:50). On 30 Dec eleven went out in one evening: the first four got about 100 views each, the later ones 0 to 8. The time picker obeys only the mouse: click a number to centre it, the wheel moves three hours a notch. Clear the description with ctrl+a and Backspace, never from a script. tiktok.com/tiktokstudio/upload?lang=en, make `input[type=file]` visible with aria-label "kaapa file input", `find` it, `file_upload` (origin https://www.tiktok.com), wait 9 s, close "Got it"/"Cancel", focus `[contenteditable=true]`, ctrl+a, Delete, type the caption with a space at the end, press "Post", look at the posts list ("under review" for a few minutes is normal). The AI switch stays off: Oskars, 30 Dec: "no label". Never "Promote".
- **YouTube** (@kaapa_latvia, channel UCfLxcs9tqs8Mj5IyVDbKSyA): studio.youtube.com/channel/ID/videos/upload?d=ud, same trick with `input[name=Filedata]`, first `#textbox` is the title, second the description (caption without the title sentence, then "kaapa.lv: viena un tā pati prece vairākos veikalos." and the hashtags), radio VIDEO_MADE_FOR_KIDS_NOT_MFK, "Tālāk" three times, radio PUBLIC, "Publicēt". **Then the big languages** (Oskars, 30 Dec: "add the biggest language translations"): title and one or two plain sentences in English, Chinese, Hindi, Spanish, Arabic, French, Bengali, Portuguese, Russian, Indonesian, German and Japanese go into translations.json, are pushed, and youtube-languages.js fills them in (Studio, Subtitri, the film). Instagram and Facebook translate captions for the reader themselves; on TikTok it depends on the language.
- **To Drafts**: /latest/posts/scheduled_posts, search the post's ID, tick it, the "..." in the side panel, "Move to Drafts", confirm. The "..." in the list row holds Download, not this.
- **Change a caption**: open the post in /latest/content_calendar, read its ID, then /latest/composer/?asset_id=..&business_id=..&business_content_id=ID&ref=biz_tools_scheduled_fb_posts_tab_edit_composer&context_ref=CONTENT_CALENDAR (works for Instagram ids too).
- Facebook gives this page only a few links a month: no web address in captions, it can be in the picture. Instagram can be planned at most about four weeks ahead.
- After scheduling add the item to log.json (date, format, topic, background colour, first words of the caption) and push with `[skip ci]`.
