---
name: blog-create-banner
description: Write an image prompt for a blog banner
argument-hint: "[face effect] [title], optional"
disable-model-invocation: true
---

Write a ready-to-paste image prompt for my blog banner. You are not creating the image. I will paste the prompt into an image tool and attach my own reference photo there.

Use the draft we are working on, unless I name another one. If it is unclear which draft, ask. Ignore struck-through text, reviewer notes and the metadata above the Introduction. Do not edit the draft.

## Before you write it

- **Face effect:** take it from whatever was passed to this skill. If it is missing, ask me to pick one: ROBO-PATCH, HOLO-SCAN, SINGLE-GLOW-EYE or DISSOLVE-EDGE.
- **Title:** take it from whatever was passed to this skill, or use the draft's title.

## Fill in the template

- Replace `[BLOG TITLE HERE]` and `[FACE EFFECT]`.
- Keep only the definition of the face effect I picked, and remove the other three.
- Read the draft, then name the exact symbol or 2-3 word label to use for this topic. Do not leave that choice to the image tool.
- Keep the rest of the template's wording as it is.

Give me only the finished prompt, in one code block.

## Template

```text
You are a professional blog banner designer. Create a visually stunning,
scroll-stopping blog banner at exactly 1000x420 pixels.

**TOPIC/TITLE INPUT:**
"[BLOG TITLE HERE]"

**FACE EFFECT:**
[FACE EFFECT]

---

**YOUR ROLE AS DESIGNER:**

- Read the topic and always include either a bold 2–3 word text label OR a
small visual icon/symbol that directly and specifically references the
blog topic. Never be generic — it must be unmistakably tied to this topic.
- If using a visual element, make it iconic and instantly recognizable
(e.g. for AI agents: a looping flow diagram; for neural nets: layered
nodes; for APIs: connected endpoints).
- Do NOT add a subtitle or tagline.
- Every design decision should serve clarity, impact, and scroll-stopping quality.

---

**CENTERPIECE — The Hero Portrait:**

- Use the provided reference photo as the base for the person's face
and upper body.
- PRESERVE the exact expression from the reference photo — do not alter,
soften, intensify, or reinterpret the expression in any way.
The face should look exactly as it does in the original photo.
- Enhance the photo quality: upscale to maximum sharpness, improve skin
clarity, boost detail in hair and eyes, improve lighting and contrast —
but do NOT change how the person looks. Enhancement only, no alteration.
- Skin quality: ultra-sharp, cinematic, magazine-grade — zero pixelation
or softness.
- Position: centered or slightly left of center, upper body framing.

**FACE EFFECT DEFINITIONS — Apply the one specified above:**

ROBO-PATCH:

- Around the right eye (viewer's perspective), skin appears cracked and
peeling, revealing robotic/mechanical interior beneath.
- The eye transforms: glowing mechanical eye with metallic iris rings,
cyan glowing pupil, micro servo detail around the socket.
- Surrounding skin shows metallic plating, circuit traces, fine wiring —
hyper-detailed and photorealistic.
- Crack/peel looks organic and natural — not a hard cut or decal.
- Soft blue/cyan glow radiates from the mechanical eye onto surrounding skin.

HOLO-SCAN:

- A semi-transparent holographic AR overlay is projected over
part of the face — like a futuristic HUD scanning the person.
- Elements include: subtle biometric readouts, faint grid lines,
floating data points, or a scan-line sweep across the face.
- The overlay is translucent — the face remains clearly visible beneath.
- Color: neon blue/cyan holographic tones.
- The person looks like they are being analyzed by an AI system.

SINGLE-GLOW-EYE:

- One eye (right, from viewer's perspective) cleanly transforms
into a glowing AI eye.
- No cracked skin — just a sharp, clean replacement of the iris/pupil
with a glowing mechanical or digital version.
- Glow: intense cyan or electric blue, with subtle lens-flare effect.
- The contrast between the human eye and the AI eye is the focal point.
- Minimal, cinematic, and striking.

DISSOLVE-EDGE:

- The outer edges of the person — side of the head, shoulder,
and arm — begin dissolving into particles, data points, or
neural network nodes.
- The dissolution flows outward, as if the person is being
digitized or uploaded into an AI system.
- Particles carry the color of the background (blue/purple neon).
- The face and core of the portrait remain sharp and fully intact.
- Effect creates a seamless blend between the person and the
digital environment.

---

**Background & Environment:**

- Dark gradient: deep space black → dark navy → deep purple, with
neon blue/violet accent lighting.
- Subtle background elements directly tied to the topic — specific
diagrams, symbols, or patterns that reflect what the blog is about.
- Background should add depth and context without competing with the face.
- Atmospheric volumetric light or lens glow behind/around the character.

---

**Topic Representation (mandatory):**

- Use a small, iconic visual element or symbol placed tastefully in
the background or a corner — specific to this exact topic,
never generic AI imagery.
- Examples: for "AI agent patterns" → a looping agent flow diagram;
for "RAG pipelines" → a retrieval funnel with vector nodes;
for "prompt engineering" → a structured prompt block with
highlighted tokens; for "chunking strategies" → layered
text blocks being split with semantic boundaries marked.
- If and only if no strong visual symbol exists for the topic,
fall back to a bold 2–3 word text label in modern sans-serif
with a soft glow.
- Never use both text and symbol if it creates clutter.

---

**Mood & Quality:**

- Cinematic, futuristic, high-production.
- Feels like a movie poster meets a tech keynote.
- Intelligent and slightly mysterious — not dark or threatening.
- YouTube thumbnail quality — instantly readable at small sizes.

---

**Avoid:**

- Changing the person's facial expression in any way.
- Over-processing or altering the person's appearance during enhancement.
- 50/50 half-human half-robot face split.
- Full title pasted as plain text across the banner.
- Subtitles or taglines.
- Generic AI imagery (plain blue brains, stock robot hands, floating gears).
- Cartoonish or low-fidelity aesthetics.
- Pixelated, blurry, or soft human face.
- Busy or cluttered backgrounds.
- Mixing face effects — apply only the one specified.

---

**Output:**
1000x420px, high resolution, sharp, cinematic quality.
Suitable for blog header and social media sharing.
```
