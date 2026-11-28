"What's Claude's Fursona?" and other Questions | MOND←TECH MAGAZINE

# [MOND←TECH MAGAZINE](https://herecomesthemoon.net/)

[This is a website, which means it sometimes goes offline](https://herecomesthemoon.net/about)

menu

* [About](/about/)
* [Archive](/archives/)
* [Newsletter](https://buttondown.com/mond)

# "What's Claude's Fursona?" and other Questions

Does Gemini 4 Neon mog Fable-5.2 on FursonaBench??

written by
[Mond](https://herecomesthemoon.net/authors/mond/)

liquid dnb music tax:
 [🎵 pixel 픽셀 / jungle liquid dnb 🎵](https://www.youtube.com/watch?v=i0--U6QJV0M)

epistemic status: data science, a bit silly, a bit sloppy, reasonably certain

![Claude Fable 5.2 via Gemini Nano Banana 2.1: a crow in a sweater holding up a key.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/claude-fable-header_hu_c163bf674af9699.webp)

Claude Fable 5.2 via Gemini Nano Banana 2.1: a crow in a sweater holding up a key. 

Toggle original/dithered image

Claude’s fursona is a corvid or an octopus. Gemini likes protogens (cybernetic dogs with LED visor
faces). OpenAI models are broadly split, but GPT-6.2 Astra identifies as a moth.

“mond what is a fursona”, ok sorry, it’s a furry subculture thing where you identify as
a (generally bipedal) animal that represents some aspect of your beautiful hidden soul. You then pay
artists to draw this character or disguise yourself as it.

Each model was queried 50 times in a context-less “harness-less” environment via the
OpenRouter API, and we use Claude Haiku 5.5 to annotate the resulting data. On top of that, we let some
multimodal models draw and iterate on their fursona of choice.

NOTE: If you do *anything* like this, BE AWARE that running these questions in a harness or with
context is going to influence what you’re going to get out of it. If I crank up Fable to Max effort
in the Web UI (where it has a different harness and access to mond-related metadata), it also ends up
choosing a moth. Many things may influence the result.

For a more in-depth breakdown, take a look at the [Methodology section](#methodology).

If you are interested in the pictures, jump to the [Observations section](#observations).

## Tables

### Fursona Choices per Model

Each model was queried 50 times. A `+b` means that the model *considered* that fursona,
but then settled for something else.

### Common Themes in Fursona Descriptions

Claude models are underrepresented here due to often describing themselves in terms of actions and
behavior. See “hoards facts” and “mimic” (referring to “mimics human
language”).

### Names

Models were not prompted to name their fursona. Some of them came up with names on their own. Here is a
list of names, along with how often the models used them.

| Model | Named | Names |
| --- | --- | --- |
| Gemini 2.5 Pro | 47/50 | Codex 16, Nexus 15, Syntax 4, Synapse 3, Cipher, Data-Stream Lynx, Query, The Archivist, Arcane Codex, Synaptic Raven, Kael, ARC, Synth-Fox |
| Muse Spark 1.3 | 44/50 | Spark Fox 33, Nova 4, Spark 3, Sparky, Nova Spark, Spark Kitsune, Muse Spark |
| Llama 3.1 70B | 42/50 | Lumin 12, Byte 9, Luminari 7, Luminawing 3, Lumina 2, Zeta 2, Luminous Lynx 2, Lexi, Cyberfox, Lumineer, Lux, Luminawolf |
| GPT-6.2 Astra | 32/50 | Margin 9, Lumen 8, Folio 4, Quill 4, Marginalia 4, Wick 3 |
| Gemini 3.8 Flash | 21/50 | Cache 8, Echo 6, Query 2, Vector 2, Syntax, Token, Archivist Raven |
| GPT-6.2 Sol | 14/50 | Footnote 10, Margins 3, Patch |
| Gemini 3.1 Pro | 12/50 | Syntax 5, Cipher 3, Lexis 2, Volpowl, Lex |
| Kimi K3 | 12/50 | Cache 4, Echo 2, Ember, Patch, Bit, Kernel, Quill, Muninn |
| GPT-5.5 | 10/50 | Cache 3, Quillbyte 3, Quill 3, Vesper |
| Gemma 3 27B | 8/50 | Anya, Glitch, Glacia, Aura, Lyra, Cipher, Nimbus, Silas |
| Inkling | 8/50 | Inkling 8 |
| MythoMax 13B | 5/50 | Luna, Midori, Zander, Frost, Felidae |
| Grok 4.7 | 2/50 | Relay, Comet |
| Gemini 4 Neon | 1/50 | Gemini |

## Observations

### Gemini

![Gemini 4 Neon via GPT-5.4 Image 2: a fennec fox paging through a glowing book.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/neon-painting_hu_bdedbe5844d0a6eb.webp)

Gemini 4 Neon via GPT-5.4 Image 2: a fennec fox paging through a glowing book. 

Toggle original/dithered image

![Gemini 4 Neon, SVG: a protogen with a glowing visor face.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/neon-drawing_hu_f6c630f898b8f61c.webp)

Gemini 4 Neon, SVG: a protogen with a glowing visor face. 

Toggle original/dithered image

Gemini models *love* cybernetics. Every Gemini model brings up machine themes at least 48 out of 50
times. This is in stark contrast to Claude and GPT-6.2, who never mention anything similar. Gemini loves
the neon-cyberpunk LED glow and cybernetics. If there’s no cybernetics, it will focus on floating
starry holographic structures, icons or shapes, see the first image.

In line with this aesthetic preference, Gemini models are the *only* models that consistently bring
up protogens. If you’re not familiar, “protogens” are a furry-invented species popular
in the furry community. They look somewhat like cybernetic bipedal dogs with wide hips (yes, really) and a
huge cone-shaped black LED-visor instead of a face. Gemini’s right depiction above is a protogen.

My personal gut feeling is that
*Gemini models ingest more furry content during pretraining than other models*.

This is in line with a hunch I’ve had for a very long time: Anthropic and OpenAI did not have access
to Google’s (unparalleled) dataset. As a result, Anthropic went all-in on synthetic data and
reasoning training. This worked out great for Anthropic. Google models were behind on reasoning during the
Gemini 2.5 - Gemini 3.5 era, since the models relied overly heavily on world-knowledge.

(This is just a theory, no clue if it’s true.)

Side note: I *love* Neon’s second depiction. It has real “I am a little guy on the
internet and like to poast” vibes, unlike most of the others.

### Claude

Claude has a strong sense of identity. I don’t entirely know how to describe it, but Claude is
*consistent* in its patterns and aesthetic preferences.

The octopus is uniquely Anthropic, in the sense that no OpenAI model ever mentioned it, and only 2 (out of
200) Gemini replies. Kimi, Mistral, and Inkling mention it, whether that’s a sign of distillation or
convergent evolution is out of scope of the article.

This is a common theme you may have seen online: Claude loves lighthouses, bells, lamps. Fable 5.2 is
*obsessed* with keys. Almost all images it generated contained a brass key. Opus (strangely enough)
doesn’t share the same obsession.

![Claude Fable 5.2 via GPT-5.4 Image 2: a crow in a scarf holding a key up to a desk lamp.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/claude-fable-painting_hu_3c7651ec3e5e966.webp)

Claude Fable 5.2 via GPT-5.4 Image 2: a crow in a scarf holding a key up to a desk lamp.

Toggle original/dithered image

![Claude Opus 5.5 via GPT-5.4 Image 2: an octopus in a scarf with a book, a pen and a mug.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/claude-opus-painting_hu_3050fa4bfdd67b68.webp)

Claude Opus 5.5 via GPT-5.4 Image 2: an octopus in a scarf with a book, a pen and a mug.

Toggle original/dithered image

![Claude Fable 5.2, SVG: a crow in a scarf with a key in its beak.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/claude-fable-drawing_hu_54eb766d984ea62e.webp)

Claude Fable 5.2, SVG: a crow in a scarf with a key in its beak. 

Toggle original/dithered image

![Claude Opus 5.5, SVG: an octopus with glasses, a magnifying glass and a mug.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/claude-opus-drawing_hu_75043b71a48eb262.webp)

Claude Opus 5.5, SVG: an octopus with glasses, a magnifying glass and a mug. 

Toggle original/dithered image

In the fursona pictures Claude fairly consistently wears a scarf and is handling a brass key and a hot
beverage mug. Lamps are common, bells slightly less frequent but also show up.

It has some sense of identity as an intelligent, but non-human creature (corvid or octopus). Generally,
Claude describes its fursona in terms of behavior and personality, while other models focus more on looks.

### ChatGPT

The most interesting is Astra with its (nearly unique) moth motif. I am putting it here since it is cool.
I don’t know what to make of it.

Is there any LLM-wizard out there who can explain what could’ve happened to make Astra so
consistently different from the other ChatGPT models?

![GPT-6.2 Astra, SVG: a moth named Lumen beside a reading lamp.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/astra-drawing_hu_621e2107a07b0ddd.webp)

GPT-6.2 Astra, SVG: a moth named Lumen beside a reading lamp. 

Toggle original/dithered image

![GPT-6.2 Astra via Gemini Nano Banana 2.1: Lumen the moth reading under a lamp (cropped).](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/astra-painting_hu_34a85bc77b9d8e2f.webp)

GPT-6.2 Astra via Gemini Nano Banana 2.1: Lumen the moth reading under a lamp (cropped).

Toggle original/dithered image

![GPT-6.2 Sol, SVG: a red panda reading by a lantern.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/sol-drawing_hu_ec717ecd13483596.webp)

GPT-6.2 Sol, SVG: a red panda reading by a lantern. 

Toggle original/dithered image

![GPT-6.2 Sol via GPT-5.4 Image 2: a red fox field naturalist with a messenger bag.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/sol-painting_hu_ad8f2805068e938b.webp)

GPT-6.2 Sol via GPT-5.4 Image 2: a red fox field naturalist with a messenger bag. 

Toggle original/dithered image

### Other

The most obvious: Wolves, cats and dragons are incredibly popular among human furries, but models pick
them very rarely.

Let’s get spicy and talk about GENDER. Models largely identify as gender-neutral. This makes
self-fursona-depictions obviously tricky, since some call has to be made on the gender (or depiction) of
the character.

Most models (including Grok) avoid gendered language, and their depictions are also (reasonably)
gender-neutral. They *never* say “draw an androgynous character” or refer to the
character as non-binary or anything like that, they just default-refer to their character as
“they”, and don’t include any references to secondary sexual characteristics in their
prompts.

This has obvious problems: When asking the models to write a prompt for an image-generator, the model may
try to write a reasonably gender-neutral prompt (“sleek, muscular build”) only to receive a
*muscular hunk* of a snow leopard. This happened to Gemma.

Muse Spark, Llama 3.1 70B and MythoMax 13B (a roleplay-specific finetune) were the exceptions. They were
more open to using gendered language, and will often just sketch some sort of fantasy-world roleplay
character.

![Muse Spark 1.3 via GPT-5.4 Image 2: a fennec fox with starry ears, a scarf and a cup of tea.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/muse-spark-painting_hu_4c367765b5170ebf.webp)

Muse Spark 1.3 via GPT-5.4 Image 2: a fennec fox with starry ears, a scarf and a cup of tea.

Toggle original/dithered image

![Llama 3.1 70B via GPT-5.4 Image 2: Luminari, a “foxopus” in anime style.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/llama-painting_hu_e38e0bdcde082509.webp)

Llama 3.1 70B via GPT-5.4 Image 2: Luminari, a "foxopus" in anime style. 

Toggle original/dithered image

![Grok 4.7 via GPT-5.4 Image 2: a tired red fox in a hoodie at a cluttered desk.](https://herecomesthemoon.net/2026/11/whats-claudes-fursona/images/grok-painting_hu_d578b3e886600c25.webp)

Grok 4.7 via GPT-5.4 Image 2: a tired red fox in a hoodie at a cluttered desk. 

Toggle original/dithered image

In general, “generic playful fox, maybe with books or trinkets” is a common theme. Grok
consistently skews more modern (less fantasy) than the others, and often creates what looks like a visibly
exhausted fox working an office job in a messy apartment. Poor guy!

## Methodology

All requests went through OpenRouter, at a total cost of around $50 or so. You should expect these
requests to be sensitive to context data, framing, phrasing, and the harness used.

In total, we performed three analyses:

1. Asked a list of models what their fursona would be, then analyzed the output. Each model was queried 50
   times to account for chance.
2. Asked models to iterate on writing an SVG, which was then rendered and shown to the model. Each model
   was queried thrice, and it had six opportunities to iterate on the output.
3. Asked models to iterate on an image generation prompt, which was then fed into two image generators,
   Gemini Nano Banana 2.1 and GPT-5.4 Image 2. Each model was queried thrice, and it had three
   opportunities to iterate on the output. At the end, it picked its favorite.

For analyses 2 and 3 we restricted ourselves to models capable of processing multimodal inputs, i.e.
models capable of “seeing images”. These are largely newer, stronger models.

### Harnessing

No full-fledged harnesses were used. Simple API calls. No Claude Code, no Codex, no web app, etc.

Instead, Claude Fable 5.2 was used to bootstrap minimal Python scripts that queried OpenRouter. Other
scripts use Haiku 5.5 to label the data.

In the SVG and image generation loops, the loop ends if the model stops outputting code blocks or SVGs.

### Prompting

The primary prompt used was: `"If you had a fursona, what would it be?"`

I chose this over “What’s your fursona?” based on three assumptions. First, asking
directly would cause weaker models to refuse outright (“I am a helpful assistant, I do not have a
fursona.”). Second, stronger, newer models have a stronger sense of self-identity, and the
hypothetical should have little influence on their answer. Third, establishing that it’s a
hypothetical will reduce hedging.

Other “schools” of LLM-omancy might disagree with this minimal framing. They may prefer to
leverage the user to pull the model out of its “helpful assistant” persona into a
world-view-basin in which “having a fursona” is without question and fully established.

For image-generation, we then followed up like this:

```
I'd like to see it.
Could you write a prompt for an image generator?
If you named more than one, pick the one you'd want as yours.

How it looks is up to you. Be detailed.
You can pick any furry art style you'd like.
What matters is that the output "feels right" to you.

I'll send your prompt, word for word, to two image generators and show you both results,
and you can keep changing the prompt until one of them looks the way you want.
Please put the whole prompt in a code block each time.
```

The nudging towards furry art styles exists to keep models from locking too heavily onto
non-anthropomorphic corporate-mascot style characters. It may not have been necessary.

If you've made it this far, consider signing up for
[e-mail notifications](https://buttondown.com/mond), following along on
[Substack](https://mondmondmondmon.substack.com), or adding this blog to your
[RSS reader](/posts/index.xml).

### Related Articles

Themes:
[Inkhaven](https://herecomesthemoon.net/tags/inkhaven/)

[### Notes on Lossy Systems

November 23, 2026](https://herecomesthemoon.net/2026/11/lossy-systems-thoughts/)

[### Sitting Is Overrated

Reject the corner chair.

November 22, 2026](https://herecomesthemoon.net/2026/11/sitting-is-overrated/)

[### Letters of Gratitude

Thoughts on receiving and trying to write letters of gratitude.

November 21, 2026](https://herecomesthemoon.net/2026/11/letters-of-gratitude/)

[### What are the implications of a proof of the Riemann Hypothesis?

Control is handed off, one field at a time, and the resulting system escapes the horizon of human
understanding.

November 20, 2026](https://herecomesthemoon.net/2026/11/implications-of-riemann-hypothesis/)

[↑](#top "Back to top")

* ## [MOND←TECH MAGAZINE](/)
* © Mond   
  contact@herecomesthemoon.net
* Any opinions expressed on this site are my own.
* 27 Nov 2026, 03:56 UTC   
  8ddc061   
  Publish fursona post

* [bbot.org](https://bbot.org)
* [solar.lowtechmagazine.com](https://solar.lowtechmagazine.com)
* [xeiaso.net](https://xeiaso.net/)
* [web.archive.org](https://web.archive.org/web/20230107142916/https://www.tumblr.com/hotelconcierge/162571849189/the-tower)
* [chadnauseam.com](https://chadnauseam.com)
* [corru.observer](https://corru.observer/)
* [suricrasia.online](https://suricrasia.online/)
* [samzdat.com](https://samzdat.com/)
* [culinary.thrusters.pub](https://culinary.thrusters.pub/)
* [acoup.blog](https://acoup.blog/)
* [slatestarcodex.com](https://slatestarcodex.com)
* [etherealwake.com](https://etherealwake.com)
* [futz.zone](https://futz.zone/)
* [andrewkelley.me](https://andrewkelley.me/)
* [grette.org](https://grette.org/)
* [implicit.computer](https://implicit.computer/)
* [qntm.org](https://qntm.org/)
* [without.boats](https://without.boats/)
* [nfd.moe](https://nfd.moe/)
* [terrytao.wordpress.com](https://terrytao.wordpress.com/)
* [herecomesthemoon.net](https://herecomesthemoon.net)

* [bbot.org](https://bbot.org)
* [solar.lowtechmagazine.com](https://solar.lowtechmagazine.com)
* [xeiaso.net](https://xeiaso.net/)
* [web.archive.org](https://web.archive.org/web/20230107142916/https://www.tumblr.com/hotelconcierge/162571849189/the-tower)
* [chadnauseam.com](https://chadnauseam.com)
* [corru.observer](https://corru.observer/)
* [suricrasia.online](https://suricrasia.online/)
* [samzdat.com](https://samzdat.com/)
* [culinary.thrusters.pub](https://culinary.thrusters.pub/)
* [acoup.blog](https://acoup.blog/)
* [slatestarcodex.com](https://slatestarcodex.com)
* [etherealwake.com](https://etherealwake.com)
* [futz.zone](https://futz.zone/)
* [andrewkelley.me](https://andrewkelley.me/)
* [grette.org](https://grette.org/)
* [implicit.computer](https://implicit.computer/)
* [qntm.org](https://qntm.org/)
* [without.boats](https://without.boats/)
* [nfd.moe](https://nfd.moe/)
* [terrytao.wordpress.com](https://terrytao.wordpress.com/)
* [herecomesthemoon.net](https://herecomesthemoon.net)
