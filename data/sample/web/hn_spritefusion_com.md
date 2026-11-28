Making a Fantasy Map Like a 16th-Century Atlas - Sprite Fusion

[![Logo](/images/logoWhite.svg)](/)

Pixel Art Tools

[AI Pixel Art Generator New](/pixel-art-generator)[AI Pixel Art Animator](/pixel-art-animator) [Tilemap Editor](/) [Pixel Snapper](/pixel-snapper) [Palette Snapper](/palette-snapper) [Normal map generator](/sprite-normals)

Resources

[Blog](/blog) [Game Dev Atlas](/game-dev-atlas) [Games](/games) [Pixel Art Gallery](/pixel-art-gallery) [Free Tilesets](/tilesets) [Free pixel art effects](/pixel-art-vfx) [Pixel Art Color Palettes](/pixel-art-color-palettes) [MCP/API](/docs/pixel-art-generator/api/mcp)

 [![Discord icon](/icons/discordIcon.svg) Join](https://discord.gg/vs4MFrzncH)

[![Logo](/images/logoWhite.svg)](/)

[![](/icons/discordIcon.svg)](https://discord.gg/vs4MFrzncH)

 

[![Sprite Fusion](/images/blog-icon-16.png)](/) / [blog](/blog) / 

# Making a Fantasy Map Like a 16th-Century Atlas

Hugo - November 25, 2026

 [![](/blog/making-a-fantasy-map-like-a-16th-century-atlas/hero.webp)](/blog/making-a-fantasy-map-like-a-16th-century-atlas/hero.mp4)

Over the last few weeks, I worked on a map of various game dev techniques for people to refer to and learn from. Like,
a real map! With each town being a technique's home, provided with a concise, illustrated example. And here we are. Today we
are diving into the making of [The Game Dev Atlas](/game-dev-atlas).

---

## That's so 1570, bro.

If you want to pull off a cohesive art direction, you need to spend most of your time learning about your reference
materials. No C code, no IDE, no sub-agents doing things. Just explore and wander on Google Images (old-school, I know),
Wikipedia, and online museum galleries.

![A board of references: engraved and hand-coloured maps of the North from 1570, the Miller Atlas, a portolan of the Black Sea, a triton, illuminated letters and pages, astronomical wheels, the Carta Marina](/blog/making-a-fantasy-map-like-a-16th-century-atlas/references.webp) 

My moodboard canvas filled with references from real historical sources

Gather things, ideas, and visuals! You should feel the inspiration (literally, as you inspire fresh air) inflating your
mind, and the first scraps of decisions starting to flow through your head, like: I want a bit of that, none of that, this
thing specifically for that part etc.

That is the whole work: what do you want? It's on you to set the quality bar and how things should be.

If you don't already know, typography conveys most of the design weight. That's just it.

**Example:** after some research I stumbled on that Luminari font that was a
great fit for what I *wanted* my map to look like. It is a paid font, and there were plenty of free alternatives, but
not quite as right as the Luminari font. Instead of saying "that's ok, this free one is the same vibe", I just paid for *the* font I found just right. Never concede terrain on your instinct!

![The quick brown fox jumps over the lazy dog, set in Luminari on the atlas's paper, plain](/blog/making-a-fantasy-map-like-a-16th-century-atlas/font-plain.webp) Plain

![What the hand and the ink do to the line, as a negative: dark wherever a letter was set off its line, inked unevenly or bitten at its edges](/blog/making-a-fantasy-map-like-a-16th-century-atlas/font-difference.webp) Mess it up a bit

![The final line as the atlas prints it: each letter a hair off its line, unevenly inked and bitten at its edges](/blog/making-a-fantasy-map-like-a-16th-century-atlas/font-inked.webp) Final

 

Luminari, by Canada Type.

 ![Five illuminated initials spelling ATLAS: each letter in red over a block of ink foliage](/blog/making-a-fantasy-map-like-a-16th-century-atlas/initials.webp) 

Illuminated initials

 

The Game Dev AtlasThe Game Dev Atlas by Sprite Fusion

Effects · Act I

Procedural VFXProcedural VFX

SF

[![[Watch the clip](/game-dev-atlas/clips/vfx/freeze-and-plasma-orb.mp4)](/game-dev-atlas/clips/vfx/freeze-and-plasma-orb.webp)](/game-dev-atlas/clips/vfx/freeze-and-plasma-orb.mp4)

Act I, fig. 14 A frost nova and a plasma orb. Each is one function call.

Instead of drawn sprite sheets for your effects, try building VFX via code! For pixel art it is super powerful and once you nail a workflow, it is also super cheap to produce. You can then tweak color, animation parameters, etc.

 

A finished technique page, everything together

## A real island.

*Claude, please generate a procedural terr...* ![The Batman slapping Robin meme](/blog/making-a-fantasy-map-like-a-16th-century-atlas/batman-slap.webp)

Just pick an existing, real island. Nowadays we do have precise elevation data for most islands on Earth. If you want a
realistic island, well, pick a real one.

![Kerguelen seen from space: a brown island cut by fjords, an ice cap in the west, dark blue sea](/blog/making-a-fantasy-map-like-a-16th-century-atlas/kerguelen-photo.webp) ![Kerguelen's elevation data drawn in grey, higher ground lighter, lit from the north-west](/blog/making-a-fantasy-map-like-a-16th-century-atlas/kerguelen-elevation.webp)

Kerguelen, from space (NASA Earth Observatory, 28 October 2016) and as elevation data (Terrain Tiles on AWS, Mapzen).

 

[![](/blog/making-a-fantasy-map-like-a-16th-century-atlas/elevation-to-map.webp)](/blog/making-a-fantasy-map-like-a-16th-century-atlas/elevation-to-map.mp4) Elevation data

## Engraving in real time.

![A detail of an engraving of the Battle of Austerlitz: Napoleon and his generals on horseback among the guns and the fallen, every shade made of fine engraved lines](/blog/making-a-fantasy-map-like-a-16th-century-atlas/engraving.webp) 

An engraving of “The Battle of Austerlitz” I own (that's how I spend my money btw) was great inspiration.

 

![The same view as the map shows it: the lands, the river and the sea washed in colour over the same lines](/blog/making-a-fantasy-map-like-a-16th-century-atlas/engraving-coloured.webp) ![Hills, a river and a town on the map as the plate alone: only the engraved lines on bare paper, strokes shading the hills and crossing on the steepest slopes](/blog/making-a-fantasy-map-like-a-16th-century-atlas/engraving-plate.webp)

![](/icons/chevronRightIcon.svg) ![](/icons/chevronRightIcon.svg)

Engraved Coloured

 

The plate, then the colour.

Some styles and colourings I've tried (click on the tabs to compare):

1

2

3

4

5

6

![A stretch of the atlas's coast where two lands meet, with towns, trees and rivers, coloured as first proposed: pale washes](/blog/making-a-fantasy-map-like-a-16th-century-atlas/style-1.webp)![The same view, limned: colour along the coast and the lands' borders, the sea left bare](/blog/making-a-fantasy-map-like-a-16th-century-atlas/style-2.webp)![The same view in full wash, as the atlas is coloured: every land washed whole in its own colour](/blog/making-a-fantasy-map-like-a-16th-century-atlas/style-3.webp)![The same view, heightened: the land pale, opaque colour on roofs, tree crowns and water](/blog/making-a-fantasy-map-like-a-16th-century-atlas/style-4.webp)![The same view on a fresh sheet: brighter paper, hardly stained](/blog/making-a-fantasy-map-like-a-16th-century-atlas/style-5.webp)![The same view, limned and heightened](/blog/making-a-fantasy-map-like-a-16th-century-atlas/style-6.webp)

### Don't be perfect!

Add some imperfections, color blends, etc. Nothing is perfect in real life, and having an eye for imperfections is what
makes things look interesting.

![The same town up close as it is, with the paper's tooth in every wash](/blog/making-a-fantasy-map-like-a-16th-century-atlas/close-hand.webp) ![A town up close, drawn clean](/blog/making-a-fantasy-map-like-a-16th-century-atlas/close-clean.webp)

![](/icons/chevronRightIcon.svg) ![](/icons/chevronRightIcon.svg)

Boring Just right

## Making towns interesting.

The point of the atlas is to showcase game dev techniques, one per town. So I decided two things:

First, I wanted small visual touches on each town's shape reflecting the technique it's about. For instance, the [Procedural Legs](/game-dev-atlas/pixel-art/procedural-legs) town shows a crawling house.

![The Procedural Legs town on the map: a hall standing on six wooden legs, a smaller house walking off along the road](/blog/making-a-fantasy-map-like-a-16th-century-atlas/town-procedural-legs.webp)

Second, I wanted organic town buildings, so I built a small procedural building system to add diversity to buildings. Risky
move: I'm a big fan of Houdini, so I could have thrown away the whole thing, and this blog post would be titled "I'm making
Houdini, but running in the browser".

Anyway, here's what my small system can build:

[![](/blog/making-a-fantasy-map-like-a-16th-century-atlas/reel.webp)](/blog/making-a-fantasy-map-like-a-16th-century-atlas/reel.mp4)

## 60fps on the web.

The map application itself is written in C using the [Kaigen](https://kaigen3d.com) engine as a headless C lib. I'm a Rust guy, but I must admit the compile time freaks me out for game dev with Rust. It took me
several iterations to reach smooth 60fps in the browser, especially with the night mode ([try it!](/game-dev-atlas)).

But I'm finally happy with how it runs right now, while I'm still tweaking things atm.

[![](/blog/making-a-fantasy-map-like-a-16th-century-atlas/night.webp)](/blog/making-a-fantasy-map-like-a-16th-century-atlas/night.mp4) 

The night mode, [try it](/game-dev-atlas)

 ![The same piece of a town of the map three times side by side as a white wireframe on black, a watch tower, houses, a tree and a ship: the ground under them drawn on the full grid, on half of it and on a quarter of it](/blog/making-a-fantasy-map-like-a-16th-century-atlas/lod-levels.webp) 

LODs implemented for the terrain mesh

The web app is written in Svelte, because I like Svelte. So the shallow routing and anything UI happen as part of the
SvelteKit app.

## Conclusion

It was a very fun project! At the end of the day, I love the creative process of making things, shaping ideas like a
material, refining details. I strongly believe that when artists leverage AI, y'all will be cooked; because they alone
know how to touch the human soul and create the surprise.

[![The Game Dev Atlas up close: the Motion and Sprites lands](/blog/making-a-fantasy-map-like-a-16th-century-atlas/cover.webp)

The Game Dev Atlas

Open the map](/game-dev-atlas)

---

## Acknowledgments and tools used

* [Sprite Fusion](/pixel-art-generator) for the pixel art in the techniques
* [Svelte](https://svelte.dev) and [SvelteKit](https://svelte.dev/docs/kit) for the web app
* Luminari by [Canada Type](https://canadatype.com) for the lettering
* [EB Garamond Initials](https://github.com/georgd/EB-Garamond) by Georg
  Duffner (SIL Open Font License) for the illuminated initials
* [Kaigen](https://kaigen3d.com) for the engine
* [NASA Earth Observatory](https://science.nasa.gov/earth/earth-observatory/kerguelen-islands-89328/) for the photo of Kerguelen (28 October 2016)
* [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/) by
  Mapzen, and [the data sources they name](https://github.com/tilezen/joerd/blob/master/docs/attribution.md), for Kerguelen's elevation

## Other bits

[![](/blog/pixel-art-rendering-trick-for-a-90s-look/explosion-cover.png)

### The Pixel Art Rendering Trick Behind “Destroy Any Website”

Read now](/blog/pixel-art-rendering-trick-for-a-90s-look)[![](/blog/making-a-game-boy-advance-game-with-gpt-6-astra/bowch-gba-ags-001-1536.webp)

### Making a Game Boy Advance game with GPT-6 Astra

Read now](/blog/making-a-game-boy-advance-game-with-gpt-6-astra)

## Get my next notes & experiments

Email address 

Website

 

Subscribe

[![Sprite Fusion](/images/logoWhite.svg)](/)

Pixel art tools for making 2D games: generate sprites, clean pixel art, and build tilemaps.

Made by Hugo Duprez.

[![](/icons/discordIcon.svg) Join](https://discord.gg/vs4MFrzncH)

Pixel Art Tools

[Tilemap Editor](/)[AI Pixel Art Generator](/pixel-art-generator)[AI Pixel Art Animator](/pixel-art-animator)[AI Pixel Art Editor](/ai-pixel-art-editor)[Pixel Snapper](/pixel-snapper)[Normal map generator](/sprite-normals)[Palette Snapper](/palette-snapper)

Resources

[Blog](/blog)[Free tilesets](/tilesets)[Free pixel art effects](/pixel-art-vfx)[How to fix AI pixel art](/pixel-snapper/how-to-fix-ai-pixel-art)[Pixel art color palettes](/pixel-art-color-palettes)[The Game Dev Atlas](/game-dev-atlas)

Guides

[API](/docs/pixel-art-generator/api)[Pixel Art Generator docs](/docs/pixel-art-generator/quick-start)[How to edit pixel art with AI](/docs/pixel-art-generator/edit-your-pixel-art)[How to generate 8-direction sprites](/docs/pixel-art-generator/generate-8-directions-for-your-pixel-art)[How to generate pixel art in the same style](/docs/pixel-art-generator/generate-pixel-art-with-style-consistency)[How to generate normal maps](/docs/pixel-art-generator/generate-normal-maps)[Tilemap Editor docs](/docs/tilemap-editor/quick-start)[Pixel Snapper docs](/docs/pixel-snapper/overview)

Community

[Discord](https://discord.gg/vs4MFrzncH)[GitHub](https://github.com/Hugo-Dz/spritefusion-pixel-snapper)[Agent skills](https://github.com/Sprite-Fusion/spritefusion-skills)[Contact](#)

Legal

[Terms](/terms)[Privacy](/privacy)

Copyright 2026 Sprite Fusion. All rights reserved.
