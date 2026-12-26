<p align="center"><img src="installateur/images/logo-159.png" alt="Pixane Photo" width="128"></p>

# Pixane Photo

[Français](README.md) · **English**

Part of the **[Pixane Suite](https://github.com/pixane-suite)**: free programs that look alike and share the same AI engine. Pixane Photo was simply called “Pixane” up to version 0.22.0.

Free photo editor for Windows, with artificial intelligence retouching **that runs entirely on your own PC**. Interface in English and French.

**Who is it for?** Pixane Photo is designed for people who are new to photo editing, or have little experience with it: the tools go straight to the point, the AI takes care of the hard work and the help explains every setting step by step. Pixane Photo does not claim to replace programs such as Photoshop, GIMP or Krita, which remain the reference for advanced work: it aims to make photo editing accessible to everyone.

> **No online AI.** Pixane Photo never sends your photos over the Internet: every AI action runs on your computer, with models installed on your disk. No account, no subscription, no limit. The Internet is only used to download the AI engine once; after that, Pixane Photo works even offline.
>
> **The AI in Pixane Photo works on your computer, not online in the cloud.** A paid service, computing on large servers, will often be faster: a little waiting is the trade-off Pixane offers you. In return, it is free and your photos stay with you. The more powerful your computer, above all the **graphics card** and its memory, the faster the work and the better the result can be (the AI can then use a higher-quality version). See [System requirements](#system-requirements).
>
> **AI is not magic**: a good result comes from one small edit after another.

## What Pixane Photo can do

**AI retouching** (several proposals each time: you pick the best one, as in Photoshop; the AI works on the chosen layer only; the result goes there, without spilling outside the selection, or into a new layer if you prefer; Undo puts everything back)
- **Erase** an object: paint over it, the AI removes it and rebuilds the background; for a title, **"Only the letters"**: the clothes or the face behind are not reinvented
- **Fill** an area: the AI invents what fits best in that spot (with or without a prompt)
- **Expand the image** beyond its edges (outpaint): the AI extends the scenery, at the size of the photo, joined without a visible seam and without invented characters (a box lets you accept them); it also redraws damaged edges (border line, frame, blurred edge, detected automatically); for a plain background, an “Extended background” proposal without AI; an optional **description** guides what is added (the AI can write it itself); 1 to 3 proposals, **mix** two proposals, or **Background only** without AI
- **Upscale**: increase the resolution (×1.5 to ×4), fast or sharper (details redrawn); small faces protected
- **Start from this one**: an option that is almost right? The AI makes variations of it (Close ↔ Free setting), instead of starting over
- **Remove** (J): one brush stroke on a small defect (wire, spot, dust), it disappears on release; **One-click erase**: one click on an object is enough
- **Clean background** (plain, gradient, grain): erased **without any trace**, halo around letters included, with the “Plain background” option made without AI
- **Move an object**: the AI rebuilds the background behind it; **Replace a text** of the photo with another one, in a similar font
- **Remove background** and **Select subject** in one click
- **Reduce noise** (grain, JPEG artefacts) and **Sharpen** (slight blur)
- **Restore an old photo** (scratches, stains, creases, grain), keeping its colours or **colourising** it
- **Edit with an instruction**: select, write “replace the text "X" with "Y"”, “change the colour of…”: the AI does it in the style of the image (transparent background kept for a text or a logo); instructions in French with the optional **translator**, which runs on the PC (translation in under a second)
- **Create an image from text** (Flux Schnell): new image or new layer, 5 formats
- **Sky**: select, replace (6 skies, edge refined between branches); **Colourise**; **Change the light** (8 lights); chosen from example thumbnails
- **Depth blur**: one click on what stays sharp, brushes to correct the AI
- **Remove people** (the AI finds them, you tick the ones to erase), **Portrait retouch** (skin smoothed while keeping its grain, eyes, teeth)
- **Recover the background** (Qwen-Image-Edit, optional module): removes an object or a person and recovers what it hid, ground shadow included; **without a selection**: the AI finds the text, people and objects, you tick what to remove
- **Faces**: **restore blurry faces** (GFPGAN), **face liquify** (eyes, face, nose, smile), **face retouch** (smile, gaze, age…) and **make-up**
- **Change clothes**, **new background** (12 settings or your description, or another photo), **suggested crop** (rule of thirds, square, 4:5, 16:9)
- Time of each calculation **measured on your PC** and shown; **before / after** usable during the calculation

**Selection**
- Rectangle, ellipse, lasso (freehand, polygonal, **magnetic**), selection brush and eraser; add / subtract with Shift / Alt; **quick mask** (Shift+Q)
- AI **object selection** and **quick selection** (SAM 3.1), **magic wand** adjusted by dragging, **text selection** (a frame around a title: only the letters, thin strokes included)
- **Refine edge** for hair, fur and soft edges; expand, shrink, feather, invert
- **Colour range**; **Pen** (paths with lines and curves, to a selection or a shape)

**Layers, as in Photoshop**
- Visibility, opacity, lock, order (buttons or **drag with the mouse**), merge, flatten, rasterize; **search a layer** by name
- Several layers chosen at once (Ctrl+click, Shift+click); **align**, **distribute**, flip, group, from the **quick access bar**
- Pixels that stick out of the sheet are kept (**Reveal all**)
- **17 blend modes**, **layer masks**, **clipping mask** (a photo inside the letters of a text), **groups**, **adjustment layers** and **fill layers** (colour, gradient, pattern) editable at any time
- **Harmonize with the background**: a pasted object takes on the light of the photo
- Non-destructive **layer styles**: drop shadow (including a realistic shadow), perspective ground shadow, inner shadow, glows, multiple outlines, bevel, colour, gradient (several colours) and pattern overlays; 24 ready-made styles (including **3D text**), saved styles
- **Smart object**: adjustments and filters editable afterwards on a layer, original pixels kept when moving, resizing or rotating it

**Tools**
- Crop, colour brush, **pencil**, **mixer brush**, **symmetry** painting, clone stamp, **healing brush**, **patch tool**, **red eye**, layer eraser, move (also with the arrow keys)
- **Eyedropper**, **zoom**, **ruler** (with Straighten), **view rotation**; **puppet warp**
- **Shaped brushes** as in Photoshop and Krita: 235 brushes and 87 patterns included, **17 ready-made styles** (pencil, charcoal, watercolour, oil, spray…), import of Photoshop (.abr), GIMP and Krita brushes; size up to 5000 px, rotation, full settings (spacing, angle, scattering, texture, dual brush…) and **tablet pressure**
- **Multi-colour gradient** with a **Photoshop-like editor** (colour and opacity stops, ready-made and saved gradients), shown **live** while you drag; on a text, it goes on the letters (the text stays editable)
- **Patterns**: paint bucket, Fill with a pattern, **pattern stamp**, Pattern overlay style (Photoshop .pat, GIMP, Krita patterns, images)
- **Paint bucket**, **editable shapes** (rectangle, ellipse, line, arrow, star, polygon, **point by point**, **freehand**); sides, star depth, rounding and points **editable afterwards**
- **Editable brush layer**: colour, size, opacity, brush shape changed afterwards, all strokes are redrawn
- **Retouching brushes**: Dodge / Burn, Sponge, Blur, Sharpen, Smudge, History brush
- **Editable text, as in Photoshop**: font, size, colour, outline, shadow, background, rotation, kerning, case, superscript, ligatures, text in a frame (justified, hyphenation), vertical text, **warp** (arc, flag, wave…), **text on a path**, **per-letter style**, glyphs, text styles
- **Spelling** (French, English) and **find / replace** in texts; **add a font** (.ttf, .otf or .zip)
- **Recover a lettering**: a title or a logo of the image becomes a vector layer, sharp at any size; **SVG layers** kept vector; **3D extrusion** layer style; **copy the material of a logo** (chrome, gold, chalk…) onto another text, without AI; **3D material** layer style (stone, metal, gold, wood…)
- **Mark**: outline a defect, with a note, to show it to the AI assistant
- **Find a similar font**: select the letters of a title, Windows reads the letters, Pixane Photo searches the installed fonts (and, if you wish, 1,960 free Google Fonts) for the ones that look most like it
- Rulers, guides, grid and snapping; **Swatches** panel (Photoshop .aco, GIMP .gpl)

**Adjustments and filters**
- Image adjustments with an **Auto** button (brightness, contrast, saturation, hue, temperature, sharpness)
- **Levels**, **Curves**, **Colour balance**, **Black & white** (with sepia toning), **Vibrance**, **Photo filter**, **Channel mixer**, **Gradient map**, **Replace colour**, Invert, Threshold, Posterize
- Filters: Gaussian blur, motion blur, **radial blur**, **lens blur**, **surface blur**, noise reduction, sharpen, vignette, **Liquify**, **lens correction**, **add grain**, **soften layer edges**
- **Creative effects**: retro (halftone, VHS, film, pixel art), painting (watercolour, oil, pencil, comic book, **spray edge**), light (lens flare, sun rays, light leaks), miniature effect, borders and frames; **colours from another image**
- Image size, **canvas size**, rotate, flip, straighten, **content-aware scale** (change the proportions without squashing the subject); transform a layer (size, rotation, **perspective**, **distort**, **warp**), **lossless** when shrinking then enlarging again (like a smart object); **perspective crop**
- **Actions**: record a series of adjustments and filters, replay it in one click, also on a whole folder; they also record the selection, layers and AI tools
- **RGB colour** or **greyscale** mode
- **16 bits per channel** (65,536 shades per colour: gradients and strong adjustments without banding), with **dithering** when going back to 8 bits; **32 bits per channel (HDR)**: colours brighter than white, preview exposure, **HDR toning**; brushes work in the image's depth

**Create**
- **Photo collage**, **panorama**, **animated GIF** (one layer = one frame), **ID photo** (official formats, 10 × 15 cm sheet), **vectorize** (SVG)
- **Paste in perspective** (onto a wall, a screen), **double exposure**, **clean a photographed document** (straightened, white background), **artboards** exported at once, **watermark** on export

**Files**
- **New image** with 34 ready-made formats (CD and vinyl covers, Spotify, books, Amazon KDP, social media, A4, posters…), units (px, cm, mm, inches, points, picas), resolution, **bleed** and **safe area** for print
- **Export for print in CMYK** (TIFF, PDF, JPEG; Windows profiles such as Coated FOGRA39) and **on-screen preview** of the printed colours
- JPG, PNG, TIFF, WebP, **AVIF**, **SVG** (open sharp at the size you want; save texts and shapes as paths), BMP, **camera RAW** (Canon, Nikon, Sony, DNG, Fujifilm…, developed in 16 bits); PNG, TIFF and PSD in **16 bits**; **HDR** images **.exr** (OpenEXR), **.hdr** and TIFF in **32 bits**; **PSD** (Photoshop) with layers, groups, masks, modes and styles; `.piximg` (Pixane Photo project, everything stays editable) and `.ora` (Krita, GIMP)
- **Several photos open** in tabs, each with its own Undo
- **Autosave** and recovery after a crash
- **Export for web** (JPEG, WebP, AVIF, PNG; size, quality, file size shown, personal information removed)
- **Batch processing** of a whole folder (resize, auto adjust, AI upscale, background, format, recorded action)
- **Print** (Ctrl+P): paper, orientation, actual size or fill the page, preview
- **New image from the clipboard**; **Export as** (a copy in another format, the open photo does not change)
- Undo / Redo (100 steps, adjustable) with a History panel and named **snapshots** (also with the mouse back / forward buttons); recent files; **next / previous photo in the folder**

**Comfort**
- Interface in **French** and **English** (Windows language by default), **translatable by anyone into their language** (an Excel workbook to fill in, tried right away); **font and text size** of your choice
- **Control Pixane Photo with an AI assistant** (**Claude, Codex, Gemini CLI, LM Studio** connected in one click; **Cursor, VS Code with Copilot** and other MCP-compatible assistants, by hand): it looks at the photo and edits it, each change can be kept or refused; **AI > Open Claude Code** opens it already connected
- **PC usage** (processor, graphics card, memory) at the bottom of the window
- **Customizable quick access bar**; **zoomable** window previews; **activity log** with nothing personal and **Report a bug** (GitHub form prepared, nothing is sent on its own); settings suited to **16 GB PCs**
- **Interface size** from 75 % to 200 % (small screens, 4K screens), also in the installer; tool icon size
- Light or dark theme, Windows accent colour; built-in guide with search (F1); **Preferences** (Ctrl+,)
- **Movable panels** and **workspaces**, **Navigator**, **Info**, **Second image** and **Small preview** (thumbnail size) panels, start screen, **full screen** (F11)
- **Search a command** (Ctrl+F), customizable **keyboard shortcuts**, **contextual bar**, **quick menu** (right-click), adjust by dragging a name, **before / after comparison**
- **One-click updates** (on request or at startup): downloaded, checked, installed in the same folder; **signed by the author** and checked before being installed
- Installer that checks the PC and downloads the AI engine itself (ComfyUI and the models), resuming after an interruption; with a ComfyUI already installed, only what it is missing

![Pixane Photo: curved text on a landscape, Artificial intelligence panel on the right](docs/screenshots/pixane-2k-en.png)

## System requirements

| | Minimum | Recommended |
|---|---|---|
| **System** | Windows 10 or 11, 64-bit | Windows 11, 64-bit |
| **Graphics card** | NVIDIA, **8 GB** of memory (for example RTX 3060 Ti, 3070, 4060) | NVIDIA RTX, **12 GB or more** (for example RTX 3060 12 GB, 4070, 4080, 4090) |
| **RAM** | 16 GB (Flux actions are then slow) | **32 GB** |
| **Disk** | 35 GB free for the AI engine | 60 GB free (with the options), on an SSD |
| **Processor** | recent 4-core | 6 cores or more |

Pixane Photo has been tested on an **RTX 3060 Ti (8 GB) with 32 GB of RAM**; the minimum is an estimate. **Without an NVIDIA card**, Pixane Photo opens and edits normally (layers, text, adjustments, filters, export…), but the AI actions do not work.

**Times measured on this test PC** (a more powerful card is faster):

| Action | Time |
|---|---|
| Object selection, quick selection | about 1 second |
| Remove background, Remove (J), Reduce noise | a few seconds |
| Sharpen (AI) | 15 to 20 seconds |
| Fill, Expand image | about 1 minute per proposal |
| Erase | about 2 minutes (4 to 7 with the Recover the background method) |
| Sharp upscale | 20 to 30 seconds per 1024 px tile |
| Restore an old photo | about 2 minutes per proposal |
| Edit with an instruction | 2 to 3 minutes per proposal |

## Download

**[Pixane Photo for Windows](../../releases/latest)** (64-bit installer, `Pixane-Photo-Setup-<version>-64bits.exe`).

The installer checks the graphics card and free space, then offers to download the AI engine from the official sites (GitHub, Hugging Face): **21.5 GB**, about 31 GB on disk. Two optional extras: **Flux Schnell** for "Sharp upscale" (11.8 GB) and **Flux Kontext** for "Restore an old photo" and "Edit with an instruction" (11.9 GB), with the French → English **translator** (290 MB, Apache-2.0). The Flux Fill and Flux Kontext models are under the **non-commercial FLUX.1 [dev] licence**: you must accept it to install them.

**ComfyUI already installed?** Pixane Photo uses it as it is: no second ComfyUI, nothing downloaded twice. At the first start, Pixane Photo checks what it is missing (extensions, AI models) and offers to download **only that**, with the list, size and licence of each item. Everything goes into your ComfyUI's own folders (even a shared models folder), without replacing or deleting anything. If it already has everything, nothing is downloaded.

> **"Windows protected your PC" message:** Pixane Photo is free and not signed, because a code-signing certificate costs money every year. Windows therefore shows this message until the program is well enough known. Click **More info**, then **Run anyway**. Check that the file really comes from this page; its SHA-256 fingerprint is given with each version.

To request a feature or report a problem: open an [Issue](../../issues) on Pixane Photo's GitHub page; for a question, the [Discussions](../../discussions). See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Where this project comes from (Why and how?)

I used Photoshop and really liked its generative AI: erasing an object, filling an area, expanding an image… It succeeded almost every time. But I no longer wanted to pay for the subscription.

I tried free solutions, such as Krita with its AI extension: the results were very random, the opposite of what I was used to. So I created **Pixane Photo**, at first for my own use: a simple editor, with AI settings chosen and tested to succeed on the first try, running entirely on the PC.

### Full transparency with you:

I want to be 100% honest with everyone: **I am not a programmer and I speak no language other than French**.

> **"I am not a developer: an AI typed most of the code, I came up with the ideas. If that does not suit you, go ahead and vibe code your own!"**

To bring **Pixane Photo** to life, I was helped by the artificial intelligence **Claude Code**: it supported me throughout the project, to turn my ideas into a program and to prepare the English version, so that the software is accessible to as many people as possible.

The program is shared here as it is, wholeheartedly, with the sole aim of being useful. It is entirely free, but as you can read in the Licence section below, it remains protected to make sure it is never sold.

Welcome to all future Pixane Photo users!

## Help: guide and questions

All the help is in the **[Pixane Photo wiki](../../wiki/Home-English)**:

- **Guide**: [Before you start, requirements](../../wiki/Before-you-start) · [The window](../../wiki/Window) · [Opening and saving](../../wiki/Opening-and-saving) · [Moving around the photo](../../wiki/Moving-around) · [Selecting](../../wiki/Selecting) · [AI actions](../../wiki/AI-actions) · [Layers](../../wiki/Layers) · [Text](../../wiki/Text) · [Crop, paint, retouch](../../wiki/Crop-paint-retouch) · [Image adjustments](../../wiki/Adjustments) · [Size, rotation, transform](../../wiki/Image-menu) · [Tips](../../wiki/Tips) · [Keyboard shortcuts](../../wiki/Shortcuts) · [Hardware and licences](../../wiki/Hardware-and-licences);
- **[Frequently asked questions](../../wiki/Frequently-asked-questions)**.

The same guide is in the program, with a search: **Help > Pixane Photo guide**.

## Helpers

Thanks to the people who help Pixane Photo. Everyone whose translation is added is listed here automatically.

<!-- aidants -->
*Nobody yet: would you like to translate Pixane Photo into your language? See
[How do I translate Pixane Photo into my language?](../../wiki/Frequently-asked-questions#how-do-i-translate-pixane-photo-into-my-language)*
<!-- /aidants -->

## Development

You need Python 3.11 and [uv](https://github.com/astral-sh/uv).

- `uv venv` then `uv pip install -e .`: prepares the environment.
- `Pixane Photo.bat` (or `.venv\Scripts\python -m pixane photo.jpg`): starts Pixane Photo.
- `construire-installateur.bat`: builds the installer (needs [Inno Setup 7](https://jrsoftware.org/isdl.php)).
- `tests\essai_*.py`: automatic tests (they do not touch your settings).
- `outils\wiki.py <folder>`: builds the wiki pages from `docs`.

| Folder | Purpose |
|---|---|
| `pixane` | The program (PySide6): window, canvas, layers, text, AI recipes, link with ComfyUI |
| `installateur` | Inno Setup installer |
| `docs` | Guides, roadmap, third-party licences |
| `tests` | Automatic tests |

## Licence

![Pixane licence: free, non-commercial, modifiable](logo/licence/licence-pixane-en.png)

Pixane Photo is published under the **Pixane Licence 1.3**, shared by all the programs of the Pixane Suite — © 2026 Georges Christophe (chrypox). The French text in the [`LICENSE`](LICENSE) file is the only one that is legally binding; [`LICENSE.en.txt`](LICENSE.en.txt) is a courtesy translation. In short:

- **Free**: free use, in companies and internally too; forbidden to sell it, rent it or include it in a paid offer.
- **Sharing**: free copying and sharing, with the licence and the author's name.
- **Modifications allowed**: anyone may modify Pixane Photo, publish their modified version ("fork") or reuse its code, provided they keep the author's name, state that the version is modified, and publish it under the same licence: it therefore stays free and non-commercial.
- **Fixes**: proposed through an Issue (ticket) or a pull request; the author integrates them, crediting their author.
- **Rights of others**: an element that does not respect a licence or your rights? Write to admin@chrypox.be.

The AI engine (ComfyUI) and the AI models are not included in Pixane Photo: they remain under their own licence, and the **Flux.1 Fill [dev]** model is under a non-commercial licence. Full list: [`docs/LICENCES_TIERS.md`](docs/LICENCES_TIERS.md).

**Code of conduct**: [CODE_OF_CONDUCT.md](https://github.com/pixane-suite/.github/blob/main/CODE_OF_CONDUCT.md) · **Security** (report a vulnerability): [SECURITY.md](https://github.com/pixane-suite/.github/blob/main/SECURITY.md) — shared by the whole Pixane Suite.
