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

## Guide

What follows is the complete guide. It is the same text as the `docs\GUIDE_en.md` file shipped with the program and shown in its **Help > Pixane Photo guide** window (with a search; **F1** opens it at the shortcuts).

<!-- guide -->
## 1. The window

| Area | Purpose |
|---|---|
| **Top bar** | Open, Save, Undo / Redo, settings of the chosen tool (size, New / Add / Remove…), zoom |
| **Tools (left)** | Hand, Move, selection tools, retouching tools, Crop, Text. A small triangle on a button = several tools: **right-click** (or click and hold) to choose |
| **"Text" panel (left)** | Text settings, shown with the Text tool (see chapter 7) |
| **Tabs (above the photo)** | One tab per open photo (as soon as there are two); a "•" marks a modified photo |
| **Rulers** | Above and left of the photo, in pixels (View > Rulers, Ctrl+R) |
| **Photo (centre)** | The photo; the selected area appears in transparent red |
| **"Artificial intelligence" panel (right)** | Erase, Fill, Expand image, Upscale |
| **"Layers" panel (right, below)** | The layers of the image (see chapter 6) |
| **Status bar (bottom)** | **AI engine** badge (blinking orange: starting; green: ready; red: problem), PC usage, **AI assistant** badge (if enabled), photo size |
| **PC usage** | At the bottom centre, four gauges updated every second: processor (**CPU**), graphics card (**GPU**), video memory (**VRAM**), memory (**RAM**). Green up to 60%, orange up to 85%, red above; the figures in GB are in the tooltip. To hide them: **View > Show PC usage** |

**Colours**: Pixane Photo uses the accent colour chosen in Windows (Settings > Personalization > Colors)
and follows the Windows light / dark mode. **View > Theme** menu: *Same as Windows*, *Light* or *Dark*.
The sun / moon button in the top bar also switches between light and dark.

**Language**: Pixane Photo is available in **French** and **English** (complete); other languages, translated by
users, are added to the list on their own with their translated share ("Nederlands — 87 %"): a text they do not have
yet is shown in English. By default it uses the Windows language if it has it, English otherwise. **View > Language**
menu (or **Preferences > Display**): *Same as Windows* or one of the languages; Pixane Photo then offers to restart to apply the language (the AI engine restarts too, about
20 seconds). Standard buttons (Yes / No / Cancel, right-click menu) follow the same language.
Layer names that already exist keep their original language. This English guide is also shown for the other
languages, like the licence.

**Translating Pixane Photo into your language**, no programming needed: **Preferences > Display > Translate Pixane
Photo into another language** (click this title to unfold it)
1. Choose your language, then **Create the translation file…**: an Excel workbook (.xlsx) with three columns,
   Français, English and Translation (on a yellow background), which also opens in LibreOffice or Google Sheets. If the
   language has already been started, what is done is already in it: you complete it instead of starting from scratch.
2. Fill in the **Translation** column. Keep the markers between braces (**{n}**, **{nom}**…, replaced by a number, a
   name…) as they are, and the **&** that underlines a menu letter; leave the first row as it is (it keeps the language
   code, for example "(nl — Nederlands)").
3. **Load a translation to try it…**: Pixane Photo reads the workbook again, leaves out damaged texts (a lost marker,
   for example: it tells you), and offers to restart. Your language is then shown with "(trial translation)", **on this
   PC only**. **Remove the trial translations** goes back to the languages supplied.
4. Send the workbook as an attachment to an **Issue** on the GitHub page of Pixane Photo. It will be added in a future
   version, and you will automatically be listed among the **helpers** ("About" window and GitHub page), under the name
   or nickname you choose (never your e-mail address). A half-filled file is useful too. Only the author adds
   translations to the software: the licence does not allow a modified version to be distributed under another name.

**Interface size**: **View > Interface size** menu: from **75 %** (very compact) to **200 %**. Everything changes
together: text, icons, buttons, panels. This percentage comes on top of the Windows scaling: on a small laptop
screen, choose 85 % or 75 % to save space; on a 4K screen, 125 % to 200 %. Pixane Photo offers to restart to apply
it (the open image is reopened). **View > Tool icon size** (*Small*, *Normal*, *Large*, *Very large*) changes only
the tool bar on the left, right away.

**Preferences** (**Edit > Preferences…** menu, Ctrl+,): all lasting settings in one place: the sections are on the
left, the chosen page on the right (the window opens again on the last section seen). Nothing changes before **OK**;
**Cancel** leaves everything as it was. The same settings stay in the menus.
- **Display**: language (with **Translate Pixane Photo into another language** unfolding below it), theme, **font**
  and **text size** (9 to 28 points; empty font: Segoe UI, the Pixane one), interface size, tool icon size, quick
  access bar, grid spacing. The language and the interface size change at the next start (Pixane Photo offers to
  restart); the rest, font and text size included, right away in every window. Font and text size change the text
  only; the interface size enlarges everything (text, icons, buttons).
- **Installed features**: *Similar font search*, *Spelling and hyphenation* and its languages: the options chosen at
  installation, which can be changed here.
- **Artificial intelligence**: *Put results in a new layer*, *Expand the image in full definition*, *Tips during calculations*;
  **AI power** (*Minimum*: processor and graphics card limited, about twice as slow, the PC stays usable; *Normal*: full
  speed, other programs go first; *Maximum*: the fastest, other programs may slow down; the choice also applies to Pixane
  Video and changes at once, even during a calculation); **AI engine memory** (automatic, normal or reduced: reduced is meant for PCs with 16 GB of RAM); **Recover the
  background** (automatic, normal or light version; with a graphics card of 16 GB or more, also **maximum quality**,
  22 GB more to download, a little slower); *Warn when this PC has little RAM*; the AI engine folder and the
  *Install or complete the AI engine…* button. Memory and version are used the next time the AI engine starts.
- **Saving**: how often the **recovery copy** is made (every 1, 3, 5 or 10 minutes, or never) and the **images
  folder** offered to open and save; **Undo (Ctrl+Z)**: number of steps that can be undone per image (**100** at
  first, from 10 to 1000; the more there are, the more memory Pixane keeps).
- **Updates**: *Check for updates at startup*, and a button to check right now.

**AI engine**: when it starts, Pixane Photo launches the AI (ComfyUI) in the background, without a window. Allow about
20 seconds. The dot at the bottom left turns green when the engine is ready; AI actions are greyed out before that.

### Panels, workspaces and comfort
- **Movable panels**: grab a panel by its title to put it on another edge, leave it floating or stack it as a tab
  with another one; the small cross closes it. **Window** menu: each panel can be shown or hidden; *Lock panels*
  freezes them. The layout is restored at the next start.
- **Workspaces** (Window > Workspace): *Essential*, *Photo retouching* (AI, Layers, Info, Navigator), *Painting*
  (Layers, Swatches, Navigator); *Save the current workspace…* keeps your layout under a name; *Back to the default
  layout*.
- **New panels** (Window menu): **Navigator** (the whole photo as a thumbnail, the red frame shows the visible part:
  click or drag to go there, zoom slider); **Info** (under the mouse: position, colour in RGB, HSV and hex; size of
  the selection and of the image); **Second image** (another open photo, side by side, to compare; *Same zoom* makes
  it follow the photo's zoom); **Small preview** (the image at the size it will be seen: thumbnail of a media library
  such as Emby or Plex, video list, cover, or another size; an artist name that is too small shows at once, and the
  preview follows every change).
- **Start screen**: with no photo open, *New image*, *Open*, *From the clipboard* and the recent files as thumbnails
  (one click opens it).
- **Search a command** (Edit, **Ctrl+F**): type a few letters ("blur", "rotate right", "lasso"); all the matching
  menu commands and tools; Enter runs the chosen command.
- **Keyboard shortcuts…** (Edit, Ctrl+Alt+K): change the shortcut of any command or tool. A shortcut already taken is
  removed from the other command (a message says so); *Default* and *Reset all to default*.
- **Full screen**: F11 (Window > Full screen).
- **Contextual bar** (View > Contextual bar): a small bar on the photo with the actions useful right now. Under the
  selection: Erase, Fill, Edit, Outline, Reverse, Deselect; without a selection: Subject, No background, Expand,
  Upscale.
- **Quick menu**: **right-click** on the photo: a wheel with your last 8 tools and, in the middle, your last colours;
  one click chooses. Esc or a click outside closes it.
- **Brush size with the mouse**: **Alt + right-drag**: right / left, the size; up / down, the hardness (the circle is
  shown with its values).
- **Adjust by dragging a name**: everywhere, the name right before a number box or a slider (Size, Opacity, Hardness,
  Radius…) can be adjusted by dragging on it left or right (Shift: faster, Ctrl: finer); the cursor becomes a double
  arrow.
- **File changed elsewhere**: if another program changes the file of an open photo, Pixane offers to reload it
  (warning you if your changes would be lost). If you keep your version, it warns you again before replacing the file
  when you save.

---

## 2. Opening and saving

- **File > Open** (Ctrl+O): JPG, PNG, TIFF, WebP, **AVIF**, **SVG**, BMP, **HDR** images **.exr** (OpenEXR) and **.hdr** (Radiance),
  and the **.piximg**, **.ora** and **.psd** (Photoshop) layered files.
  The photo is rotated according to the camera orientation.
- **Double-click on a file** (a .piximg in File Explorer) while Pixane Photo is already open: it opens in a new tab of
  the open window, which comes to the front (no second Pixane Photo).
- **Open with**: in File Explorer, right-click an image (JPG, PNG, SVG, PSD…) > Open with > Pixane Photo (installer box
  that associates .piximg files; Pixane Photo does not become the default program for images).
- Camera **RAW files** (Canon .CR2 / .CR3, Nikon .NEF, Sony .ARW, .DNG, Fujifilm .RAF, Olympus .ORF, Panasonic
  .RW2, Pentax .PEF…): they open like a photo, developed with the camera's white balance (LibRaw library); then
  retouch with the adjustments (Levels, Curves, Balance…). The RAW file is never replaced: **Save** suggests
  another file (JPG, or .piximg if there are layers).
- **SVG** (.svg, .svgz: logos, icons): a vector drawing, sharp at any size; Pixane Photo asks **at which size** to open
  it, then it becomes a pixel image. **Dropped on a photo**, it becomes a **vector SVG layer** whose long side is half
  that of the photo: the drawing is kept as it is inside the layer and redrawn **sharp at any size** (Ctrl+T to enlarge,
  rotate or move it; the preview is sharp as soon as you release the mouse, even before you validate). It can get a layer style (outline, shadow, 3D extrusion…). It stays vector in a **.piximg**
  project and when saved as SVG; *Rasterize* turns it into an ordinary image (to paint or erase it). **Save** never
  replaces the original drawing.
- **Save** (Ctrl+S), **Save as** (Ctrl+Shift+S):
  - **.piximg** (Pixane Photo project): Pixane Photo's own format. Keeps **everything**: layers (names, order, visibility,
    opacity, lock), **editable texts** and **editable layer styles**. Suggested automatically when the image has several layers or a text.
  - **.ora** (OpenRaster): to **share with Krita or GIMP** (open format). Keeps the layers, but texts become
    images.
  - Good to know: a .piximg file is built like an .ora file; renamed to .ora, it also opens in Krita or GIMP.
  - **.psd** (Photoshop): to **work with Photoshop**. Keeps the layers (names, order, visibility, opacity, lock);
    texts become images. A photo opened from a PSD is suggested as PSD.
  - **PSD files opened in Pixane Photo**: RGB or greyscale, 8 or 16-bit, with layers, **groups**, **layer masks**,
    **blend modes** and **layer styles** (drop and inner shadow, glows, stroke, bevel, colour and gradient overlays),
    which stay editable. Pixane Photo does not reproduce Photoshop adjustment layers, clipping masks or groups in "pass
    through" mode (opened as Normal): a message says so when opening, as the result may then look different. A CMYK
    PSD opens flattened (a single layer). Large .psb documents are not supported.
  - **PSD files saved by Pixane Photo**: layers, groups, masks and blend modes are kept; styles are baked into the
    pixels; an adjustment layer becomes an image layer (the adjusted result).
  - **.svg**: **text** and **shape** layers become vector paths, sharp at any size (texts are no longer editable, but the
    font is not needed to see them). **Photos** are included as images. A blend mode, style, clipping mask, group or
    adjustment layer is turned into an image **together with everything below it**. To turn a photo or a logo into
    paths: *Image > Vectorize*.
  - **JPG** (quality 95), **PNG**, **TIFF**, **WebP**, **AVIF** (very light, keeps transparency): the **flattened** image (what you see, layers merged).
    A message reminds you of this if the image has several layers.
  Camera information (EXIF) and the colour profile are kept.
- **Undo** (Ctrl+Z) / **Redo** (Ctrl+Y or Ctrl+Shift+Z): every edit and every selection can be undone (30 steps).
  The mouse **back** and **forward** side buttons do the same.
- **During work not yet confirmed** (Transform, Expand frame, Crop): Undo (or the back button) undoes **the last
  gesture** of that work (e.g. the rotation, keeping the size); at the start, it abandons the work. Redo (or the
  forward button) redoes the undone gesture.
- **History panel** (tab next to "Layers"): the list of steps. Click a step to go back to that moment; click a step
  further down to redo the next ones. A new edit discards the steps "ahead".
- **File > Recent files**: the last 10 images opened or saved (*Clear the list* empties it).
- **Several photos at once**: *Open* accepts several files at a time (Ctrl+click or Shift+click in the dialog),
  and several files can be dropped on Pixane Photo. Each photo has its own **tab** and its own **Undo** (Ctrl+Z only
  affects the photo shown). Switch photos: click the tab, **Ctrl+Tab** / **Ctrl+Shift+Tab**. **File > Close photo**
  (Ctrl+W, or the tab's cross) asks to save if needed. Opening a photo that is already open just goes to its tab.
- **Autosave**: every 3 minutes, each modified photo is copied (layers, texts, styles and masks included) to
  `%LOCALAPPDATA%\Pixane\recuperation`, without slowing you down. If Pixane Photo closes badly (crash, power cut), it
  offers to **reopen these copies** the next time it starts; they open "to be saved", with the original file name.
  The copies are deleted when the photo is saved or closed, and when Pixane Photo closes normally.
- **If an error occurs**: when a command fails, Pixane Photo shows it and writes it to
  `%LOCALAPPDATA%\Pixane\erreurs.log` (useful to report the problem).
- **Help > Activity log…** (`%LOCALAPPDATA%\Pixane\logs`): what Pixane Photo does, day by day. Always on, it
  records the essentials: startup and closing (version, Windows, language, processor, memory, graphics cards), photos
  opened and saved, updates, each error message shown, errors and AI operations that fail. If Pixane Photo
  **crashes**, or if its window **stops responding** for 10 seconds, it writes there what each of its threads was
  doing. Kept **60 days and 50 MB** at most. **Nothing personal**, even in the file: paths, addresses (web, e-mail,
  IP), names between quotes, file names, your account name and the PC name are replaced by `<chemin>`, `<adresse>`,
  `<nom>`; a photo is shown by an anonymous mark ("image #3fa2"). **Nothing is sent** on its own. The window shows the
  lines, the most recent at the top, **errors in red** and detail in grey, with boxes for each part (program, images,
  AI, updates), **Technical detail**, **Errors only**, a period (today, 7, 30 or 60 days) and a search (Ctrl+F); it
  follows new lines live, and a chosen line is shown in full at the bottom.
  - **Troubleshooting mode** (box at the bottom, until Pixane Photo is closed): also records each command with its
    key, menu or button, the answer given to questions, the duration of each long operation, the size of opened photos
    (never their name), window freezes longer than 1.5 seconds, the memory every 5 minutes and, when turned on, the
    environment and the saved settings. Over one day, detail stops at 25 MB.
  - **Report a bug…**: prepares a report, in French or English depending on the language of the software (summary,
    steps to reproduce, actual and expected result, frequency, environment, settings, folded log: the lines shown,
    otherwise the last 30 minutes), copies it to the clipboard and opens GitHub's "New issue" page with the report in
    it (if it is too long, paste the full report with Ctrl+V). You read it again and click "Create" yourself (free
    GitHub account; an issue is visible to everyone): nothing is sent without you.
- **Where can I see what happened?** Help > Activity log, box **Errors only**. **I found a bug**: turn on
  troubleshooting mode, do again what causes the problem, then **Report a bug…**.
- **Help > Prepare a report for the author…**: a .zip file on the **Desktop**, with what you write (what happened,
  your opinion), the PC description (Windows, processor, memory, graphics cards and drivers, screens, installed Pixane
  programs) and the logs of the last 7 days: programs of the Suite, installers, AI engine. No photo, video or project;
  your Windows account name and the PC name are replaced. **Nothing is sent**: open it to read it, then send it
  yourself (e-mail, messaging, or attached to an Issue on GitHub).
- **File > Export as…** (Ctrl+Alt+Shift+W): a copy **for a normal send** (printer, friend, USB stick): full size,
  full quality, resolution, colour profile and camera information kept. JPEG, PNG (with transparency), TIFF, WebP, AVIF or SVG.
  The open photo does not change (it still needs saving if it was modified); Pixane Photo never offers to overwrite the
  original photo and remembers the last format chosen.
- **File > Export for web…** (Ctrl+Alt+Shift+S): a light copy for the Internet, without touching the photo.
  - **Format**: JPEG (photos), **WebP** (lighter at the same quality, keeps transparency), **AVIF** (often even lighter), PNG (lossless).
  - **Shrink: longest side** (for example 2048 px); never enlarged.
  - **Quality** (30 to 100; about 80 is enough for the web).
  - The **file size** is shown live.
  - Camera information (EXIF: model, date, sometimes location) is **removed** by default (box to keep it).
    Suggested name: `<photo>_web.jpg`.
  - The **resolution** is always written (JPEG and PNG): a shrunk A4 image stays a 21 × 29.7 cm A4 in a word
    processor or when printed.
- **File > Watermark…**: a **text** ("© your name") or a **logo** (transparent PNG recommended) placed on
  **exported** images. Settings: font, bold, colour, **position** (9 places) or **repeated over the whole image**,
  size (in % of the width), opacity, margin, angle, soft shadow; preview on the open image. Tick **Add the watermark
  to every export**: it is then added by *Export as*, *Export for web* and *Batch processing* (in those two windows,
  a box removes it for one export). The photo itself never changes.
- **File > Batch processing…**: the same work on **a whole folder** of photos.
  - **Photos to process** (source folder, never modified) and **Results in** (another folder).
  - Options: **Shrink** (longest side), **Auto adjust** (brightness, contrast, temperature, like the Auto button),
    **AI upscale ×2** (RealESRGAN), **Remove background** (results as transparent PNG), **Format** (keep, JPEG,
    WebP, AVIF, PNG) and quality, **Add to name** (e.g. `_web`).
  - Two photos with the same name (`photo.jpg` and `photo.png`): the results are numbered (`photo_web.jpg`,
    `photo_web_2.jpg`); a photo to process is never replaced.
  - A bar shows progress; **Stop** finishes the current photo then stops. A photo that causes a problem is listed
    at the end; the others are done.
  - **Action**: an action recorded in the **Actions** panel (see chapter 9) is played on each photo.
  - RAW files in the folder are processed too.
  - Safety: if the results would go into the same folder under the same name, Pixane Photo refuses (the originals
    would be replaced).
- **File > Next photo in the folder / Previous photo in the folder** (Ctrl+Alt+Page Down / Page Up): opens the neighbouring
  photo in the same folder; the current photo is closed if it has not changed. Handy to sort or retouch a series.
- **File > Print…** (Ctrl+P): the visible image (all layers), with a **page preview**.
  - **Printer**, **Paper** (A4, A5, A3, Letter, 10 × 15, 13 × 18, 20 × 30 cm), **Orientation** (automatic: like
    the image), **Margins**, **Copies**.
  - **Size**: *Fill the page* (within the margins), *Actual size* (from the image resolution) or *Chosen width* in
    cm.
  - Pixane Photo shows the size on the sheet and the dots per inch; under 150 it warns that the print may be blurry
    (AI > Upscale can help).
- **File > New image…** (Ctrl+N): an empty image, as in Photoshop. A **preview** shows the shape of the sheet,
  its background and the guides (bleed, safe area).
  - **Ready-made formats** (on the left): **album covers** (CD, 12-inch and 7-inch vinyl, 3000 × 3000 px for
    Spotify, Deezer, Apple Music), **books** (pocket, novel, Amazon KDP, e-book), **social media** (Instagram, Story,
    Facebook, YouTube, X), **print** (A3, A4, A5, photos, posters, business card, flyer), **screen** (HD, Full HD,
    4K). **Save this format…** keeps your own formats in **My formats** (size, unit, resolution, bleed, safe area, mode and background); the last format used is offered next time.
  - **Width, height and unit**: pixels, inches, centimetres, millimetres, points or picas (1 inch = 2.54 cm =
    72 points = 6 picas). Changing the unit does not change the image.
  - **Orientation**: Portrait or Landscape swaps width and height.
  - **Resolution** (dpi, dots per inch): **300** for print, **72** for screen. It is **kept in the file** (.piximg,
    PSD, JPEG, PNG, TIFF): a printer will see the right size.
  - **Mode**: RGB colour or **greyscale** (see *Image > Mode*), and **8, 16 or 32 bits per channel**: 8 bits
    (16.7 million colours, like JPEG, PNG and the web), 16 bits (gradients and adjustments without banding), 32 bits
    (HDR: colours brighter than white). The last choice is remembered; can be changed later with *Image > Mode*.
  - **Background**: white, transparent, black or a colour of your choice.
  - **Bleed** (print): band added all around, trimmed off by the printer (usually 3 mm): the background must run to
    the edge of the image. **Safe area**: margin inside the finished size where nothing important goes (text,
    face). **Guides** are placed automatically on these two lines.
  - At the bottom: the size in pixels, the printed size and the memory used.
- **File > Export for print (CMYK)…**: for a printer who asks for CMYK (the four inks). Pixane Photo works in RGB and
  converts when exporting, as printers recommend.
  - **Format**: TIFF (the safest), PDF or JPEG.
  - **CMYK profile**: those installed in Windows, nothing to download. Ask your printer which one they use; in
    Europe it is often **Coated FOGRA39** (coated paper).
  - **Rendering intent**: *Perceptual* for photos, *Relative colorimetric* for logos and flat colours. **Black point
    compensation**: ticked, shadows keep their detail.
  - The **resolution** is written in the file; the photo is not changed (suggested name: `<photo>_cmyk.tif`).
  - Before exporting: **View > Print preview (CMYK)** (Ctrl+Alt+Y) shows on screen the colours as they will come out
    (very bright blues and greens often get duller). Click it again to go back to the normal view; the image is
    never changed.
- **File > New image from clipboard** (Ctrl+Alt+V): opens the copied image (screenshot, other program…).
  **Ctrl+V** with no photo open does the same.

---

## 3. Moving around the photo

| Action | How |
|---|---|
| Zoom (where the mouse is) | Mouse wheel, Ctrl++ / Ctrl+-; magnifier buttons: in the middle |
| Fit to window | Ctrl+0 |
| Actual size (100%): one image pixel = one screen pixel | Ctrl+1 |
| Move the view | **Hand** tool (H), or hold **Space** and drag, or drag with the **middle button** |
| Move **a layer** | **Move** tool (V): only the selected layer moves (the Hand only moves the view) |
| **Zoom tool** | **Zoom** tool (Z, grouped with the Hand): click = zoom ×2, **Alt**+click = zoom ÷2; drag a frame to zoom exactly on it |
| **Rotate the view** | **Rotate view** tool (Shift+H, grouped with the Hand): drag to turn the display like a sheet on a table (Shift: by 15°); double-click: straight view. Also **View > Rotate view left / right** (Ctrl+Alt+← / →) and **Straight view**. **The photo does not change**: only the display turns (handy to paint a stroke in the right direction) |
| **Compare before / after** | **View > Compare before / after** (Ctrl+Alt+B): a divider on the photo, on the left the photo as opened, on the right the current photo; drag to move it. Nothing is changed. Esc or Ctrl+Alt+B to finish. Also works **while the AI is computing** (**Before / after** button in the waiting window) |

### Rulers, guides and grid (View menu)
- **Rulers** (Ctrl+R): in image pixels, 0 at the top-left corner of the photo; a line follows the mouse.
- **Guides**: drag from a ruler onto the photo to place a blue line (horizontal from the top ruler, vertical from
  the left one). With the **Move** tool (V), grab a guide to move it (the cursor becomes a double arrow
  over it); dragged off the photo, it disappears. *New
  guide…* places one at an exact position, *Clear guides* removes them all, Ctrl+; hides or shows them. They are
  saved in the .piximg file.
- **Grid** (Ctrl+'): regular lines over the photo; *Grid size…* sets the spacing (100 px by default).
- **Artboards** (Image > Artboards…): named areas of the same image (e.g. "Instagram", "Banner"), from the
  selection or the whole image, shown as blue dashed frames; *Export all artboards…* saves them at once, each in its
  own file (PNG, JPG or WebP). Kept in the .piximg file.
- **Ruler** (tool grouped with the Eyedropper): drag from one point to another (Shift: in 15° steps); the length,
  the angle and the x and y distances are shown in the top bar. **Straighten** rotates the photo so that this line
  becomes horizontal (or vertical if it is closer to it) and crops the empty corners: draw the ruler along a tilted
  horizon, then Straighten. Esc or *Clear* removes the ruler.
- **Mark** (tool grouped with the Eyedropper): drag a box around a defect to **show it to the AI assistant**. Click a
  mark to write a note ("pink stain", "damaged letter"); Alt+click removes it; *View > Clear the marks* removes them
  all. The assistant gets the exact place and the note. The marks do not change the image: they are neither exported nor
  saved in the file.
- **Snap** (Ctrl+Shift+;, on by default): rectangle selection, gradient and shapes snap to guides, to the photo's
  edges and to the grid (when shown), within 8 screen pixels.

---

## 4. Selecting (telling the AI where to work)

The selected area appears in **transparent red**. You do not need to "outline" an object:
you can simply **paint over it**.

The selection tools share **two buttons** in the left bar (small triangle): the "by hand" tools and the
"automatic" tools. **Right-click** the button, or click and hold, to choose; or press their key directly.

| Tool | Key | Use |
|---|---|---|
| **Rectangle** | M | Rectangular selection |
| **Elliptical selection** | | Ellipse or circle (works like the rectangle) |
| **Lasso** | L | **Freehand**: draw an outline freehand, button held down; the shape is closed automatically. **Polygonal** (choice in the bar, remembered): one click per point; click the first point, double-click or Enter to close, Backspace removes the last point, Esc cancels |
| **Magnetic lasso** | | Click on the edge of the object, then follow that edge: the line **snaps** to the outline by itself. Click = anchor point (also placed automatically); double-click, Enter or click on the start to close; Backspace removes the last anchor; Esc cancels |
| **Selection brush** | B | Paint the area. Ideal for an object, some text, a wire… |
| **Selection eraser** | E | Remove from the selection by painting |
| **Object selection** (AI) | O | Drag a frame around an object, or click on it: the AI cuts it out |
| **Quick selection** (AI) | Q | Roughly paint over the object: the AI finds its outline |
| **Magic wand** | W | One click on a colour: the whole area of similar colour (no AI) |
| **Text selection** | Y | A frame around a text: only the letters, thin strokes included (no AI) |

- **Rectangle, ellipse and lassos**, as in Photoshop: a new selection **replaces** the old one. Holding **Shift** when you
  start drawing **adds** to the selection, **Alt** **removes**. A single click without drawing **deselects**.
  The **New / Add / Remove** pills in the top bar choose the mode without a key.
- **Selection brush**: it always adds to the selection; **Remove** pill or holding **Alt**: it removes (like the
  selection eraser).
- **Brush size**: "Size" slider in the top bar, or the `[` and `]` keys.
- **Select** menu: *Select all* (Ctrl+A), *Deselect* (Ctrl+D), *Invert* (Ctrl+Shift+I).
- **Arrow keys** (with a selection tool: rectangle, lasso, selection brush, magic wand, quick or object selection):
  the selection moves by **1 pixel** (Shift: **10 pixels**). Only the outline moves, not the image; a single Ctrl+Z
  undoes all the presses.
- **Select > Modify selection**: *Expand…* or *Shrink…* by a number of pixels, *Soften edges…* (gradual edge,
  useful for image adjustments).
- **Quick mask** (Select > Quick mask, **Shift+Q**): the selection is painted with the colour brush or the pencil:
  **white** selects, **black** removes, grey half-selects; the blur tool softens its edge. A red banner reminds you of
  the mode; Shift+Q to finish. The layer is not touched.
- **Select > Select subject (AI)** (Ctrl+Alt+S): the AI finds the main subject (person, animal, object) and selects
  it. See chapter 5, "Subject and background".

### Object selection and quick selection (AI)
They use Meta's **SAM 3.1** model (1.6 GB, installed with the AI engine). The AI understands the **whole object**
(a person, a car, a piece of furniture…), even when its colours vary, and follows its real outline. About one second
per request (a few seconds the first time).
- **Object selection (O)**: drag a **frame** around the object, or **click** on it. Like the rectangle: the new
  selection replaces the old one; **Shift** adds, **Alt** removes (or the New / Add / Remove pills).
- **Quick selection (Q)**: roughly **paint** over the object (on it, or along its outline). As in
  Photoshop, each stroke finds **its own** object, which is **added** to the selection: a stroke on a title then a
  stroke around a person give the title + the whole person. Green dots show what the AI must keep. **Alt + paint**
  over a part to leave out (red dots): the AI corrects the objects already found. A selection cleared (Ctrl+D) or
  changed by another tool starts again from scratch; so does **Esc**.
- Ctrl+Z undoes each step. Fine-tune the result afterwards with *Modify selection* (expand, soften…).

### Text selection (Y)
To take a **text** (cover title, handwritten letters, gradient or outlined text) without the background, even when a
similar colour touches it. No AI, in less than a second. In the magic wand's group (right-click its button) or key
**Y**.
1. **Drag a frame around the text**, leaving a little background all around: Pixane Photo looks at what touches the edge
   of the frame (the background) and selects what stands out from it (the letters). Very thin strokes and letter
   edges are taken softly (progressive selection). Nothing outside the frame is taken.
2. **Correct with a click**, inside that frame:
   - **Alt + click** on an extra piece (a bit of photo): it is removed;
   - **Shift + click** on a missed piece: it is added;
   - with **Ctrl** as well: this whole colour in the frame (handy for many fringes or spots).
3. **Shift + frame**: adds another text; **Alt + frame**: removes the text in that frame.
- **Solid letters** (tick box): the inside of the letters is taken too (patterns in a letter, inside of O and A).
  Handy to erase or move a text. Without it, only small holes (JPEG grain) are filled.
- **With the glow** (tick box): the glow around the letters (neon, outer glow) is taken too, **with its transparency**
  (strong near the letters, then lighter and lighter). **Copy** (Ctrl+C) gives it without the background that was behind
  it: pasted on another picture, the text keeps a true halo. Erase, Fill, Edit and Recover the background take the whole
  glow area; Erase and Recover the background find it even without the tick box.
- Tips: a frame that cuts the letters a little on one side does not matter. If the background behind the text is a
  busy photo, a tight frame helps; a piece of photo entirely inside the frame is removed with Alt + click.
- Ctrl+Z undoes the last frame or the last correction.

### Find a similar font
Which font was used for this title? Pixane Photo searches **the fonts installed on the PC** for the ones that look most
alike (no Internet, nothing is downloaded).
1. Select the letters with **Text selection (Y)** (a solid block does not work: only the letters are needed).
2. **Selection > Find a similar font…**, or the **Similar font…** button in the tool bar.
3. At the top of the window, **the letters picked up** are shown **in black on white**, whatever their colour (white
   text shows too): check that they are complete.
4. **The letters**: Windows **reads them by itself** (text reading built into Windows 10 and 11, nothing is
   downloaded) and fills the box in a few seconds. **Check them**: they must be exactly those of the image, in the
   same order, with capitals (separate lines with "/"); correct or type them if needed. Then **Search**. A few
   seconds (the more fonts are installed, the longer it takes).
   - If the number of typed letters does not match the image, Pixane Photo says so (the comparison is then less
     precise);
   - if the image is in capitals and you typed lower case, it also searches in capitals and says so.
5. The closest fonts are shown first, written with your letters, with their likeness in %. The comparison is made
   **letter by letter**: the spacing between letters (often widened on covers, "C O L D P L A Y") does not count,
   and bold text also finds its font.
   - **Apply to the chosen text**: if the chosen layer is a Pixane Photo text, it takes this font;
   - **Create a text with this font**: new text layer in place of the letters, with their colour (the letters in
     the image stay: erase them afterwards if needed);
   - **Copy the name** of the font.
- **Option** (box in the installer, or **View > Similar font search**): to be fast, Pixane Photo prepares the list of
  your fonts **once only**, in the background, one minute after starting. The time depends on the **number of
  installed fonts**: about 1 min 20 (and 15 MB) for 1,200 fonts. Unchecked: the feature is
  hidden, nothing runs in the background, and this list is deleted.
- **Add a font**: **File > Add a font…**, or the **+** button next to the list. Choose one or more .ttf, .otf or .ttc files, or
  the downloaded **.zip** as it is. The font is installed for your Windows account: it can be used in other applications too, and
  is removed in **Windows Settings > Personalisation > Fonts**.
- **Font installed while Pixane Photo is open**: it appears right away in the font list (message in the bottom
  bar), without restarting.
- **Free Google Fonts** (option, unchecked by default: box in the installer, or **View > Free Google Fonts**, or
  Edit > Preferences): the search also compares the **free fonts of Google Fonts** (about 1,960 families, free
  licences, mostly OFL: commercial use included).
  - Once only, in the background: Pixane Photo downloads the regular style and the bold styles of each one (**about 200 MB**, from
    Fontsource: api.fontsource.org and cdn.jsdelivr.net) into `%LOCALAPPDATA%\Pixane\polices-google`, then prepares
    their list (a few minutes). They are **not installed** in Windows: they are used for comparing.
  - **Very bold** titles (Montserrat Black, Poppins Bold…) and slanted ones are recognized in their real style: during the
    search, Pixane Photo downloads the few styles it is missing (about 50 KB each).
  - The **best fonts to download** always have a place in the list (up to 4).
  - In the results, a Google font that is not installed is marked **"free, not installed (Google Fonts, licence)"**.
    **Download and install**: all its styles (bold, italic…) are installed in Windows for your account (no
    administrator rights), usable right away in Pixane Photo and your other programs. *Create a text* or *Apply*
    with a Google font installs it first.
  - **Update**: by itself every 30 days (new and changed fonts downloaded, fonts removed from Google Fonts deleted),
    or right away with **Edit > Preferences > Installed features > Update Google fonts now**.
  - Unchecked: the Google fonts folder is deleted (installed fonts stay installed).

### Magic wand (W)
One click on a colour selects the area of similar colour. No AI, instant.
- **Adjust by dragging**: after the click, **keep the button down and drag right** (wider) **or left** (narrower): the
  selection follows live. The tolerance found is kept for the next click.
- **Tolerance** (0 to 255, 32 by default): accepted colour difference. Colours are compared the way the eye sees
  them, and the starting colour is taken over 3 × 3 pixels: photo noise matters less.
- **Contiguous** (ticked): only the area clicked; unticked: all similar colours in the image.
- **Soft edges** (ticked): gradual edge, no jaggies.
- **Fill holes**: adds what is completely surrounded (birds in a sky, reflections on an object…).
- **Visible image** or **Chosen layer**: what the colours are compared on.
- Shift adds, Alt removes, like the rectangle.

### Colour range (Select menu)
Selects **all the pixels of a colour**, across the whole image (the magic wand only takes neighbours).
- **Click** the colour you want in the preview; **Shift+click**: add a colour; **Alt+click**: remove one.
- **Tolerance**: how far similar colours are taken (soft edges). A darker red (in the shade) counts as red.
- The preview shows the **selection** (white = selected) or the **image**; the selection is also shown on the photo.
- *Invert*: everything but these colours. **Selection**: new, add to the selection or subtract from it.

### Refine edge (Ctrl+Alt+R, Select menu)
For a rough selection around **hair, fur, foliage or soft edges** (for example after *Select subject* or a quick
lasso): Pixane Photo recomputes the edge from the photo's colours.
- **Radius**: width of the band recomputed around the edge. Increase it until the strands appear; outside this
  band, nothing changes.
- **Smooth**: softens a jagged edge. **Edge contrast**: sharper edge. **Shift edge**: negative pulls it in (removes
  a fringe of the old background), positive pushes it out.
- **View**: the subject **on black**, **on white**, the mask in **black & white**, or the selection in red. Pick a
  background that contrasts with the old one to judge the edges.
- **Output**: a **new selection**, or the **mask of the chosen layer** (the background is then hidden, not erased:
  see *Layer masks*).
One step in Undo. The computation takes one to three seconds on a large photo.

### Cut, copy, paste, delete (Edit menu)
They work on the **layer chosen** in the Layers panel:
- **Copy** (Ctrl+C): copies what is selected (the whole layer if there is no selection). The copy keeps its
  transparency; it can also be pasted into another program.
- **Cut** (Ctrl+X): copies, then erases the selected area (it becomes transparent).
- **Paste** (Ctrl+V): puts the copied image in a **new layer**, at **the same place** if it comes from Pixane Photo, in the
  centre if it comes from elsewhere (screenshot, another program…). Then move it with the Move tool (V). To enlarge
  or shrink it: **Ctrl+T** (see *Transform layer*).
  - The image always keeps **its actual size** (a 2048 px image pasted into a 1027 px photo stays 2048 px). What
    extends beyond the canvas is kept in the layer (dashed frame around it, see *Pixels outside the canvas*); to
    shrink it: **Ctrl+T**.
- **Drop an image** (a file from Explorer, or an image from a browser) **onto the open photo**: it arrives in a **new
  layer**, at its actual size, centred where you release it. A project (.piximg, .psd, .ora), or a file dropped
  outside the photo, opens in its own tab.
- **Delete selection** (Del): erases the selected area of the layer (transparent).

A **locked** layer is protected; a **text** that is cut or deleted becomes an image. Ctrl+Z undoes everything.

The other tools: **Move** (V) moves the content of the **chosen layer** (a moved text stays editable; what goes
outside the canvas is kept and can be brought back; refused on a locked layer).
- **Arrow keys** (Move tool): nudge the chosen layer (or the text) by **1 px**, **10 px** with Shift. Holding a key
  down: a single step in Undo. They also work right after a click in the Layers panel, and nudge the Transform
  (Ctrl+T) frame in progress.
- A **frame with handles** surrounds what is on the layer (or only the selected part, if there is a selection):
  **drag inside** to move; **a corner** changes the size keeping the proportions (Shift: free); **the middle of a
  side**, only the width or the height; **just outside a corner** (cross cursor), you rotate. As soon as a handle is
  touched, it is the *Transform* mode (like Ctrl+T): **Enter** to keep, **Esc** to cancel.
- **Quality**: the layer is resized as in Photoshop, each pixel taking into account all
  the ones it replaces: a reduced image (even a lot, for example after an Upscale) stays clean, without broken lines
  or grain. Without rotation, the layer is placed on whole pixels: a simple move never blurs it. During the gesture, the
  preview is fast; **as soon as the mouse is released**, the layer is at full quality, even if you move on without
  validating. Same quality for *Image > Image size* and for the Upscale (layer brought back to its size, other
  layers enlarged). A simple move changes no pixel.
- **No loss when shrinking then enlarging again** (like a Photoshop *smart object*, with nothing to do): each layer
  keeps its **best version** (for example the one after an Upscale). Shrink, validate, do something else, save,
  reopen the project… then enlarge again: Pixane Photo starts again from this best version, and the image comes back
  **exactly as it was, pixel for pixel**, up to its original size. Works with Move (handles), Ctrl+T,
  *Image > Image size*, rotate, flip, crop, align. It is saved in the **.piximg** project (which gets a little bigger).
  - If you **change the pixels** of the layer (brush, eraser, AI, filter…), the changed version becomes the new
    reference (the old one would erase the work).
  - Enlarging **beyond** the best version makes the image softer: those pixels never existed (use the Upscale).
  - Transforming only a **selected part** of the layer: the current version becomes the reference.
  - In Ctrl+T, the percentages are counted from the best version (100 % = its original size).
- The **Show transform controls** box (at the top) hides it if it gets in the way. No frame on an empty, locked
  or hidden layer.
- **Text layer**: the same frame (Move and Text tools, or Ctrl+T) changes the size of the text like that of an image;
  the **font size** follows and the text stays **editable**.

The **Layer eraser** (G) **really** erases the pixels of the
chosen layer (see chapter 6); it is grouped with the colour brush and the clone stamp.

**Tip (text, cursive, thin objects)**: cover each letter completely, edges included, with a brush slightly wider
than the stroke; don't forget the shadow or outline if there is one. Pixane Photo already enlarges the area a little
(about 16 px) to catch blurry edges.

---

## 5. AI actions

Each action offers **several results**: you pick the best one, as in Photoshop.
The result you keep goes **into the chosen layer** (the one highlighted in the Layers panel): it becomes part of it
and follows it when you move, transform or resize it. Ctrl+Z goes back. The AI works **on the chosen layer, and
only that one**, even if other layers are visible: so choose the photo's layer before starting.
- The result **does not go outside the selection**: the AI retouches a little around it for the join, but Pixane Photo
  only keeps the inside, plus a blend of a few pixels, so that no edge shows.
- **Transparent** areas (transparent background, cut-out logo, text alone) **stay transparent**: no black is added,
  neither in the proposals nor in the result (Upscale too). So that the AI sees clearly what is on them, Pixane Photo
  shows these areas on a plain contrasting background (dark behind white text, white behind a dark logo), then
  removes that background from the result, letter edges included.
- It goes into a **new layer** ("Erase 1", "Fill 2"…) when the chosen layer cannot receive it (text, group,
  adjustment layer, hidden or locked layer). A message at the bottom says so.
- **AI > Put results in a new layer** (tick box): each result goes into a new layer, as before; handy to compare
  with the original by hiding the layer.
- **What the AI looks at**: the pixels of the **chosen layer** alone. A text or another photo placed above is neither
  seen nor copied. If the chosen layer is not an image (text, group, adjustment) or is almost empty around the
  selection (new layer above a photo), the AI looks at the visible image.
- **Transparent holes** (for example the letters of a text cut out of a cover): with **Erase** and **Fill**, the
  holes that are in the selection and surrounded by the image are **filled**, opaque, with what surrounds them.
  Transparency that continues outside the selection (around a cut-out photo, beyond the edge of a cover) stays
  transparent.

### Result chooser
- Click a thumbnail to see it full size.
- **Zoom in to see the details**: **mouse wheel** (zooms under the mouse), **drag** to move around,
  **double-click** to switch between the whole image and actual size (100 %) and back. **Fit** and **100 %** buttons
  at the bottom; keys **+** / **-**, **0** (fit) and **1** (100 %). The zoom level is shown at the bottom left.
- The **other image previews** can be zoomed too (items to remove in Recover the background, watermark, printing,
  straighten, canvas, document, collage…): **wheel** to zoom under the mouse, **drag** to move, **double-click** to
  go back to the whole image. A simple click keeps its effect (ticking an item).
- The zoom and the spot you are looking at **stay the same** when you switch thumbnails or hold "see the original":
  you compare exactly the same detail (even after an Upscale, where the original is smaller).
- **Hold to see the original**: while the button is held down, the photo from before is shown.
- **More options**: runs the AI again for new versions (they are added to the previous ones). They always start
  again from **the original image**: the selected thumbnail is not used as a starting point.
- **Start from this one** (Erase, Fill, Expand): when an option is **almost right**, select it and click here. The AI
  starts again from that option, on the same area, and only redoes part of it: it keeps the overall shape and
  changes the details. The **Close ↔ Free** slider sets how much it may change (Close: small touch-ups, almost the
  same image; Free: the same idea, reworked more; in the middle by default, then your last setting). The variations
  are added to the thumbnails ("Variation of 2"…): you can always go back to an earlier option, or start again from
  a variation. Same time as an option (about 1 min each). A big shape flaw (misplaced object) is only fixed by
  moving towards **Free**.
- **Mix…**: when one option is good on the left and another on the right, or when a single spot failed. Choose **Start from**
  and **Take from**, then a **half**, or draw a **frame** on the image. The mix becomes one more option, at once, without any
  new computation. After *Expand the image*, mixing the left and the right leaves no seam: the original photo in the middle is
  the same everywhere. **Blend** sets how soft the transition is.
- **Keep this result**: applies the chosen version (can be undone with Ctrl+Z). The selection (brush, lasso,
  rectangle) then disappears; Ctrl+Z brings it back with the previous photo.

### While computing
A window shows the current step, a **progress bar**, the elapsed time and the **estimated time left**.
A reminder is written there in small print (AI is not magic, you move forward by small edits), followed by **tips** that
change every 10 seconds, those of the current action first. To hide them: Edit > Preferences > Artificial
intelligence, *Tips during calculations*.
**Cancel** stops the computation. **You can still look at the picture**: wheel (or Ctrl++ / Ctrl+-) to zoom, drag to
move it; the tools that change it wait until the end. The **Before / after** button in this window (or Ctrl+Alt+B) compares the
photo as opened with the current photo: drag the white line, Esc to finish. It shows what is already done, not the result being
computed; it is greyed out until the photo has changed.

**The AI in Pixane Photo works on your computer, not online in the cloud.** A paid service, computing on large servers, will often be faster: a little waiting is the trade-off Pixane offers you. In return, it is free and your photos stay with you. The more powerful your computer, above all the **graphics card** and its memory, the faster the work and the better the result can be (the AI can then use a higher-quality version).

### Erase (Shift+E)
Removes what is painted in red and rebuilds the background.
- **An object, a person, a vehicle**: if **Recover the background** is installed, Erase uses its method
  (Qwen-Image-Edit). It redraws what the object was hiding, without putting another object in its place, and keeps the
  neighbouring objects. If part of what you selected is still there (a rider's horse), it is removed in turn: allow
  about 9 minutes then. 2 options, 4 to 7 minutes in all otherwise (8 GB graphics card).
- **Otherwise** (Recover the background not installed, PC with little memory, shadow or edge added by the analysis,
  clean background, image with transparent holes), two combined methods: **LaMa** (fast, erases cleanly), then a
  finishing pass with **Flux Fill** (more realistic). Results offered: 2 Flux versions + the "LaMa only" version, about
  2 minutes.
- Also works on a thin selection (letters picked with the magic wand): every pixel touched by the selection is
  erased, even on a soft edge.
- **Text over a picture** (a selected title, name or sign, for example with Text selection): if **Recover the
  background** is installed, Pixane Photo first **fills the letters** with the colours around them, then the AI
  (Qwen-Image-Edit) **repaints these patches** so the dress, the curtain, the scenery… are continued: no letters and
  no ghost remain. 2 options, about 2 minutes each. On a clean background (plain, gradient), the method below is
  used, with its "Plain background (no AI)" option.
- **Only the letters**: when the selection is mostly text, Erase asks what should be redone. **Only the letters** (shown in
  orange on the photo) redoes just the pixels of the letters, in a few seconds; the rest of the photo does not change. Best
  for a thin title over clothing, lace, hair or a face (otherwise the AI reinvents what is behind it). A slight blur may remain
  where large letters were: then take **The whole area**. The question is not asked on a clean background.
- **Clean background** (plain, soft gradient, with or without grain): a **Plain background (no AI)** option is added,
  first in the list. Pixane Photo extends the background itself, with its grain, and removes the **halo** around the
  letters: no trace. The AI options are also brought back to the background colour. The **Remove** tool (J) does the
  same.
- **Analysis before erasing**: Pixane Photo looks around the painted area. If it finds **the object's shadow** (shown
  in purple: otherwise a dark patch would remain) or a **missed edge of the object** (in orange: the AI would redraw
  it), it offers them, ticked; untick what you don't want, then **Erase**. The enlarged area is one Undo step.
  "Don't analyse any more": can be changed in Edit > Preferences > Artificial intelligence.
- **Grainy background** (watercolour paper, film, noisy photo): the nearby grain is put back into each proposal that is
  too smooth, and a **Texture from nearby (no AI)** proposal is added (Erase and Fill): the colours around carried on
  smoothly, and the texture taken just next to it. It never invents an object. On a line of text, the letters of a
  very close neighbouring line are no longer bitten. Only the grain is taken: never a face, letters or an outline nearby.
- **Flat colour, gradient, paper** (logo or text on a smooth background): a **Smooth (no AI)** proposal is added (Erase
  and Fill). The area is filled with the softest surface that exactly meets the edge of the selection, then the nearby
  grain is put back: no smudge, no squares, no step in tone. It is often the best one.
- **Tone matching**: on such a background, every proposal whose tone does not meet the surroundings (area slightly
  darker or lighter, drawing a line at the edge) is gently corrected, keeping its detail. For a glowing object (neon),
  include its whole halo in the selection. Where the AI spills slightly out of the selection, the original background
  is put back: no thin line around the area.
- **Neon halo**: on a dark background, the halo of a glowing object that spills out of the selection is added to it
  automatically before the calculation (visible; Ctrl+Z removes it). Only the soft glow is taken: a nearby object
  (wing, hand, fabric) stays out.

### Fill (Shift+R)
Redraws the area painted in red.
- **Without text** (recommended): the AI invents something that fits the rest of the photo. It starts from the
  background cleaned by LaMa: even next to a title, it does not invent letters again. If the area cuts through a
  title, the pieces of letters inside the area are first filled with the surrounding colours (no fake words); the
  rest of the title does not change. The same goes for **Erase**.
- **Each option is checked** (Erase, and Fill without text): if the AI still wrote fake words inside the area, or
  drew a character in place of what you erase, Pixane finds them and has them redone by LaMa (which invents neither
  letters nor people). A few more seconds, only when there is something to redo; nothing changes outside the area.
- **With text** ("Optional text" field, preferably in English): describes what you want to see instead.
- 3 options, about 1 minute each.

### Edit with an instruction (Shift+M)
Changes the selected area from what you write, keeping the style of the image: “replace the text "burn the fire"
with "Flame"”, “make the jumper red”, “replace the cup with a glass”, “remove the glasses”… (**Flux Kontext**
model, to be added in Install the AI engine).
- Select the area (brush, lasso, object selection…), then **Edit** (AI panel card or AI menu). Without a
  selection: the whole image.
- Write the instruction. **Examples**: choose one, it is inserted; replace the “…”.
- **Between quotes** (« … » or "…"): text to be written as is (never translated).
- **Important: the AI only understands English well.** An instruction in French, Polish or any other language,
  sent without translation, works badly: the AI guesses, and the result is often random (nothing changes, the text
  is copied instead of replaced, or replaced twice…). Two solutions, your choice:
  - install the **translator** (French → English, 290 MB, on your PC, nothing is sent over the Internet): you
    write in French, **Translate** shows the English sentence, which you can correct;
  - or write the instruction **directly in English** (the only solution for other languages for now).

  If your instruction does not look like English and is not translated, Pixane Photo warns you when you click Edit; you
  choose: **Install the translator…**, **Correct**, or **Send anyway**.
- Write the text between quotes **exactly as in the image** (accents, capitals).
- The translator
  It is installed by **Pixane Photo's setup program** (“Instruction translator” page), with the “Install the
  translator…” button, or with its box in **AI > Install the AI engine**
  (“Install” window, or “Complete the AI engine” if ComfyUI was already there): ticked while it is not installed,
  greyed out afterwards. **Translator folder… Change…**: you choose where to store it (by default,
  `%LOCALAPPDATA%\Pixane\traducteur`). Not inside the folder where
  Pixane Photo is installed (D:\Programmes\Pixane\Pixane Photo…): it is replaced at each update, Pixane Photo refuses it.
- The translator starts in the background as soon as the window opens (about ten seconds, while you write), then stays ready until Pixane Photo is closed: each translation is then almost instant.
- The AI works on a piece around the selection (more detail than with the whole image); the result is only kept
  inside the selection and where it really changes: the rest keeps its original pixels.
- **Layer with transparency** (text, logo without background): the AI sees this layer alone, and the result keeps
  a transparent background. Otherwise it sees the visible image and the result is opaque.
- Proposals: 1 to 4, about 2 to 3 minutes each on an RTX 3060 Ti (the window shows the time measured on your PC). Elaborate handwriting is well imitated but slightly less fine
  than the original; accents and long texts are sometimes misspelled: ask for more proposals.

### Expand image (Shift+A)
Extends the photo beyond its edges: the AI invents the rest of the scene.

Two frames appear on the photo:

| Frame | Look | Purpose |
|---|---|---|
| **Expansion frame** | white dashes, **square handles** in the accent colour | Drag it **outward**: the added area is shown as a grey checkerboard |
| **"Damaged edge" frame** | **red** dashes, round red **handles** | Drag it **inward**: the red hatched strip is a damaged edge (border line, stroke, blur, torn corner…) that will be **discarded, then redrawn** by the AI |

- When both frames are on top of each other (at the start), the **direction of your drag** decides:
  outward = expand, inward = damaged edge.
- **Shift** while dragging: the opposite side moves the same way (expand left and right at once, for example).
- **Automatic detection**: when opened, Pixane Photo finds damaged edges and already places the red frame on them:
  light or dark border lines, a **frame** or border of another colour, a **blurred edge**, a plain band (thumbnail
  bar, edge of a screenshot), up to 4% of the side. You can adjust it or set it back to 0.
- **Bar at the top of the photo**:
  - **Expand** row: what is added on each side, as a % of the photo (0 to 200%);
  - **Damaged edge** row: the strip to redo on each side, in pixels;
  - **final size** of the image;
  - **Start** (or Enter) / **Cancel** (or Esc);
  - **Description** row (optional): what the AI should add, for example "crowd, smoke, cloudy sky". When empty, the
    AI guesses from the image and may invent off-topic objects or people; a description guides it (without
    preventing everything: "crowd" can bring a person into the foreground). In French or English (translated on
    this PC if the translator is installed). **Describe (AI)**: the AI looks at the photo and writes the description
    itself (in English: kind of image, style, scene, background, lighting, colours), which you can correct before
    starting; a few seconds. This button needs the **Qwen3.5 2B** model (4.2 GB, Apache-2.0), optional: box in the
    installer and in *AI > Install the AI engine*; without it, the button offers to install it.
  The boxes and the frames follow each other: changing one updates the other.
- **Final size** = original photo + expansion. The damaged edge does not shrink the image: it is replaced.
- **Image surrounded by empty space** (e.g. a square photo pasted into a wider image, with transparency on the left
  and right, or top and bottom): the frame starts from **the photo itself** (the dotted line shows the image
  edge). **You choose the size**: drag the frame into the empty space, just a little or up to the image edge (it
  snaps there), or beyond it to enlarge the image. The AI extends the photo inside the frame; the rest of the empty
  space stays transparent. The frame starts from the photo **of the selected layer**: what is in other layers
  does not count (so select the layer of the pasted photo). Thin isolated strokes do not count either. The **red circles** (damaged edge) work too: drag them inwards to have a doubtful edge of the photo redrawn. The half-transparent edge of a photo pasted then shrunk is always redrawn (no light line at the seam). Transparent holes inside the photo stay
  transparent.
- The join between the photo and the addition is made by Pixane Photo: the original photo is kept **pixel for pixel**,
  with a gradual blend and colour matching, so that no line is visible. In **plain backgrounds** (sky, wall, dark
  background), the addition is brought back to the photo's level right up to the edge: no lighter part and no bands
  ("ghosting"), and the faint **swirls** the AI sometimes leaves in these backgrounds are smoothed out (fine grain
  and what is really drawn, such as a star, are kept). This join is redone after *Full resolution*.
  The seam is not a straight line: it runs where the photo and the addition look most alike. The **texture** (grass,
  fabric, sand, wall…) of the addition is brought to the same strength as that of the photo.
- **No invented character**: each option is checked (object selection SAM 3.1, a few seconds); if the AI added someone,
  the place is redrawn without them, then what is left (or the whole addition if almost everyone comes back; one to
  three minutes each time, depending on the card); next to a crowd, the AI first paints the scenery without seeing the people of the
  photo, then only finishes those cut by its edge; an
  option that still has one is discarded if there are others. Kept: the characters of the photo, those cut by its edge
  (they are continued), and a **crowd** already there (it is continued; not a posing **group**, and not if your
  **Description** only speaks of the scenery: then nobody is added). Without SAM 3.1 installed: no check.
- **Duration of the checks**: all the options are checked first, and the good ones are kept at once. The others are corrected
  for a limited time: about 3 minutes if there is already a good option, 10 otherwise (more on a slow PC). The **See what
  is ready** button (waiting window) stops these corrections and shows what is ready; look closely at an option marked
  *not checked* or *imperfect*.
- **No other image stuck beside it**: with a cover (title, drawing), the AI sometimes does not continue the photo and draws an
  unrelated image beside it, with a sharp cut. That side is then redone by itself (one to two minutes): the AI only sees the
  photo near the edge, with your **Description** or, without one, the material of the edge described on your PC. Edges already
  in the photo (flag, wall) and the outline of a person it continues do not count. If another image comes back, the proposal
  is discarded; if they are all like that, the first one is shown, marked as imperfect, to be checked: then try *Extended
  background* if it is proposed, a description of the scenery, or a smaller addition.
- **Background only (no AI)** (button of the bar): continues only the background, by calculation: plain colour, gradient, light on a
  wall, paper, with the grain of the photo. A few seconds, nothing is invented, and the AI engine is not needed. If a subject touches
  the edge to extend, Pixane Photo says so and does nothing: use **Start** (with the AI), or enlarge only the other sides.
- **Keep the edge tone** (box in the bar, unticked each time it opens): the light and colours of the addition stay close to
  those of the edge of the photo, instead of getting darker or changing hue further away. Useful for a floor, a wall, paper or
  smoke; leave it unticked for a sky or a scene whose colours change. A side redone because another image was stuck there is
  always matched this way.
- **Accept characters** (box in the bar, unticked each time it opens): tick it to leave the AI free; nothing is then
  checked. It **ticks itself** when the **Description** asks for characters (“a man in the distance”, “a crowd”…); you can
  untick it. The box does not stop the AI from drawing them: the check removes them, and it may miss one.
- **Number of proposals** (in the bar, 3 at first, remembered): with **1**, the result comes much sooner; *Other proposals* then
  makes another one if it does not suit you.
- About 1 minute per proposal (2 to 3 minutes in *Full resolution* on a 2 million pixel image, measured with an RTX
  3060 Ti). On a large photo, the AI computes the addition smaller: it is then enlarged by
  **RealESRGAN** (a few seconds), adjusted to have **the sharpness of the photo**, no more and no less.
- **Extended background**: when the edges to expand are **plain** (cover background, smooth sky, gradient), one more
  option, made **without AI**, is added to the others: Pixane Photo itself continues the photo's background, row by row,
  with the same grain. No visible join or swirl, and it is instant. It does not appear if an object touches the
  edge (it would be stretched); a title, a frame or a disc **near** the edge does not prevent it. Exception: on a **dark edge** (night cover,
  grainy black background) or **nearly plain** (paper of a scanned cover), it is offered too (unless an object touches that edge): the AI tends to invent
  objects or another paper there. The texture of the edge (paper relief, grain) is carried on **without a repeating
  pattern**, the tone softens away from the photo (no streak), and an edge darkened or
  lightened by the scan is brought back to the tone taken a little further in.
- **Very grainy photo**: the AI receives the photo denoised (otherwise it invents shapes in the grain and leaves blurry
  patches); the photo itself does not change, and the grain is put back into the added part.
- **Description**: describe only the **scenery** to continue (colours, material, light). Never name a person or object
  already in the photo: the AI adds copies of it on the sides. Leaving it empty is often best.
- **Description**: describe only what should be there. A negation ("no people", "without text") is removed before the
  calculation: the AI cannot read it and took it as a request for people.
- **Text in the photo** (title, name on a cover): it is hidden from the AI during the calculation, then put back as
  it was. The AI no longer extends it into fake words in the addition; if it still writes some in the addition, they
  are found and redone (as for Erase). An option where the AI put the photo inside a frame (black or white border)
  instead of extending it is only shown if there is no other. *Start from this one* and *Full resolution* do not apply to it (it is already at
  full size).
- **Full resolution** (box in the bar, ticked by default): the AI draws the addition **directly at the size of the
  photo**, up to 2 million pixels (1920 × 1088), with a card of at least 8 GB. Without the box: on an image reduced to 1
  million pixels, faster but less fine. If the expanded image is much larger (about 5 million pixels and more), once
  the option is chosen, the addition is also **redrawn at the real size**, in 1024 px pieces, keeping its shape, and
  gets the **same grain** as the photo. Slower: about 30 s to 1 min per piece (the waiting window shows "Piece 2 of 6" and the time left).
  **Cancel** during this work keeps the option as it is. No effect on a small photo (already done at its real size).
- **Tips** for a realistic addition: expand in small steps (20 to 30% at a time) rather than 100% at once; compare
  the options ("More options"); mark a border or frame as a damaged edge.
- **Layers**: all layers are shifted onto the new canvas; the addition and the redone edge go into the chosen
  layer (usually the photo), or into an "Expand 1" layer with the *new layer* option.
- If the photo contains text, the AI sometimes invents meaningless letters in the addition: use "More options".

### Upscale (Shift+U)
Increases the resolution (number of pixels) of the photo.

| Setting | Values | Effect |
|---|---|---|
| **Sharp** | default | RealESRGAN enlarges, then **Flux redraws the details** tile by tile. Slower (about 20 to 30 s per 1024 px tile) but sharp |
| **Fast** | | RealESRGAN only: a few seconds, but may look smoothed ("plastic") |
| **Scale** | ×1.5 to ×4 (×2 by default) | How many times larger |
| **Strength** (Sharp mode) | 0.10 to 0.60 (0.35 by default) | Freedom given to Flux: low = faithful to the original, high = more invented detail |
| **Part of the original** | 0 to 100 (0 by default) | The original, simply enlarged, is mixed into the AI result: 20 to 40 looks more natural, with fewer small invented details (faces) |
| **Protect small faces** | Checked by default | A small face (less than about 240 px high) keeps the features and colours of the photo, all the more so when it is small: the AI changed its mouth or eyes. Needs SAM 3.1 (otherwise the box is not shown) |

**How to set the strength** (Sharp mode): RealESRGAN first enlarges (faithful but a little smooth), then Flux goes
over it to redraw the details; the strength sets how much this 2nd pass does.
- **0.10 to 0.25** (light): very faithful, few details added. For **faces, text, logos**, which must stay exact.
- **0.35** (default): good balance, recommended in most cases.
- **0.45 to 0.60** (strong): lots of detail, but the AI **invents** some (a face or a text may change a little).
  For **landscapes, vegetation, fabrics**, which lack texture.

The window recalls this under the Strength box (fuller tooltip on hover).

**Nothing invented in flat areas** (Sharp mode): without instructions, Flux tends to "see" things in a plain area
(cover background, smooth sky) and adds spots, ghost text or drawings there. So Pixane Photo keeps its work only where the
original image really has detail (lines, text, photo texture); flat areas are taken from the original image simply
enlarged, and the colours stay those of the original. Nothing to set: it is automatic.

**Graphic image** (cover, logo, poster: mostly flat areas): Pixane Photo recognises it and suggests strength **0.25** right
away, because on text Flux may change a letter (seen in a test: "fig. 5" became "ftp. 5"). For a very simple graphic,
**Fast** mode is often enough.

**Invented colour spots**: if the AI puts a small spot of a tint the original does not have at that place, its colour is
brought back to that of the original by itself. A defect already in the original (a JPEG block at the edge of a lip) gets
sharper with the rest: *Part of the original* softens it.

The window shows the final size before starting; while computing, the progress counts the tiles.

**What should be processed?** (top of the window; the last choice is remembered)
- **Whole image**: the whole image and all its layers get larger (e.g. 1000 × 1000 -> 2000 × 2000). A photo with a
  single layer is simply replaced by the result. With several layers (or the *new layer* option), all layers are
  enlarged (simple smoothing) and the AI result arrives, complete, on an "Upscale 1" layer on top.
- **The chosen layer, sharper**: it keeps its size and place, the AI redraws it sharper (e.g. a small pasted photo
  enlarged with Ctrl+T, now blurry). The whole image does not change.
- **The chosen layer, enlarged**: only this layer gets larger (e.g. pasted photo 400 × 400 -> 800 × 800, in the same
  place); **the whole image keeps its size** (e.g. 1000 × 1000) and the other layers do not move. What goes beyond the
  image is hidden but kept (bring it back by moving the layer).

For the chosen layer: only its content is sent to the AI, and around it the layer stays transparent. With the *new
layer* option, the result arrives in a layer on top and the original stays. A locked layer is refused.

**Small texts and grain**: small lines of text (less than 28 px high) are enlarged sharply, without being redrawn by the
AI, which could make them unreadable. A very grainy image is first denoised, then a grain of the same strength is put
back on the result: the AI no longer blows the grain up into blotches (whole image or one layer, also in Actions and
batch processing). Extend the image also puts the photo's grain back
into the added part.

### Subject and background
**BiRefNet** model (MIT, 444 MB, installed with the AI engine; if it is missing, **AI > Install the AI engine…**
adds it). A few seconds.
- **Remove background** (Shift+B, AI panel or AI menu): the background of the **chosen layer** becomes
  transparent, the subject stays. Save as PNG, PSD or .piximg to keep the transparency. Ctrl+Z undoes it.
- **Select subject** (Ctrl+Alt+S, Select menu): selects the subject without erasing anything, for example to
  adjust it (Ctrl+U), or *Invert* (Ctrl+Shift+I) to work on the background.

### Create an image from text (AI menu)
Describe the image (subject, colours, light, style): **Flux Schnell** creates it, about **30 seconds** per
proposal. Example prompts in the list (abstract background, landscape, texture, illustration, portrait); as with
*Edit with an instruction*, a prompt in another language can be translated into English on your PC.
- **Result**: *New image* (square for an album cover or social media, 4:3, 3:4, 16:9, 9:16) or *New layer in the
  open image*, at its size (for example a background behind a cut-out).
- Also works **with no image open**: a new image is created.
- In the result window, **Start from this one** gives variants of the chosen proposal.
- The AI is bad at writing text: add text afterwards with the Text tool.
- Flux Schnell model (Apache-2.0), installed with the AI engine (*Flux Schnell* box).

### Replace a text (AI menu)
To change a word on a cover while keeping the same style.
1. Draw around the text with the **Text selection** tool (Y).
2. **AI > Replace a text…**: Windows reads the letters, and Pixane Photo immediately looks for the closest font
   (check the letters read, correct them if needed).
3. Type the **new text** ("/" for a new line), pick the font in the list if the first one is not right, then
   **Erase and replace**.
4. The AI erases the old text (area slightly enlarged so the letters' edge goes too; usual suggestions window),
   then the new text is placed **in the same place and at the same height**, in its colour, as an **editable Text
   layer**.

### Recover the background (Shift+F, AI menu)
Removes an object or a person and **brings back what was behind it**: the bench, the wall, the pavement, the
grass… are continued naturally, with their lines and their light. For large areas (a person, a bin, a car), it is
more realistic than **Erase**.
- Paint or select the object (a little wide is better), then **AI > Recover the background**.
- The AI first looks at what is outlined and **names** it (Qwen3.5), then **Qwen-Image-Edit** rebuilds the
  surroundings (2 proposals).
- Pixane Photo then puts the result back **exactly in place** (the AI sometimes shifts the image by a few pixels),
  removes the **shadow** the object left on the ground, lays the photo's **grain** back and changes **nothing
  outside** the area.
- Approximate duration: 1 to 2 minutes per proposal (8 GB graphics card).

**Without a selection: the AI finds, you choose.** If nothing is selected, the AI spots everything that could be
removed: **text** written on the image (titles, names, signs), **people**, the **main subject** (even without a name:
a concept car, a sailing boat) and more than 110 kinds of **objects** (vehicles, boats, planes, animals, bins, signs,
poles, street lights, cables, cranes, umbrellas, suitcases, flags, logos, furniture…). A window shows them on the
image and in a list; what is **ticked** (in red) will be removed. At first, only the **text**, **people**,
**vehicles**, **animals** and **building-site** items are ticked; the other objects found (poles, street lights,
furniture, suitcases…) are offered **unticked**: a street light is often part of the scenery. The AI gives each object
a confidence score: doubtful ones are not offered, and those it is not quite sure about are offered unticked. If what is
ticked covers almost the whole image, Pixane Photo warns before computing: too little scenery is left to guess the
background. A proposal where something remains is marked "imperfect, please check":
- **Keep only the background** ticks everything, main person included: for an album cover, a poster or a studio
  photo where you only want the backdrop;
- **I'll choose** unticks everything: then click in the image (or in the list) on what should be removed, for
  example the tourist or the car in a landscape. Another click unticks;
- **Remove what is ticked**: the AI rebuilds the background behind it; what is not ticked is **protected** and does
  not move. An object held by a removed person (guitar, bag, umbrella) goes with them. If the AI kept (or redrew) a
  ticked person or object, Pixane Photo notices and makes another attempt by itself (a little longer); if it is still there, or if a
  piece of the person was redrawn (a hand), it is erased from its surroundings. A small ticked object, long and thin
  (a bow, an arrow, a stick), that the AI left as it was is erased the same way. When what remains is large (a whole
  person), erasing it would leave a blurry patch: that proposal is then shown only if there is no clean one;
- **Text on a plain-coloured sign or label**: the letters are erased with the sign's own colour, without AI; its shape
  and border do not change;
- **Glow around letters** (neon): it is added automatically to what is removed, here and in Erase; the glow of
  neighbouring letters you did not pick stays;
- **Text on a plain colour** (a banner, a small panel, a white background): Pixane Photo extends the colour under the
  letters, without AI; the panel stays intact. When everything ticked is like this, the result is applied at once,
  with no proposals window (Ctrl+Z to undo);
- **Only select**: what is ticked becomes the selection, to complete if the AI missed something, then run Recover
  the background again.
- **Spotting takes time**: the AI looks for each kind of item **one after another** (more than 110 kinds: people,
  vehicles, animals, street objects, furniture…), plus the text and the main subject. Allow **2 to 3 minutes** before
  the choice window opens (the waiting window says so), then 1 to 2 minutes per proposal. That is the price for
  missing nothing; with a selection, this step is skipped.
- **What a person holds** (guitar, bag, phone, bottle…) and touches is removed with them, so it is not left floating
  on its own. Furniture, the rug and the television stay.
- **Item by item**: items far from each other are each redone in their own, more detailed piece of the picture, then
  put back in place. The recovered background is sharper, especially on a small picture or when there is a lot to
  remove; the computation takes a little longer (one pass per group of items).
- When the text **is** the design (decorated letters on a white background, a logo), select the text and use
  **Erase** instead. Small, isolated and widely spaced letters may not be found.
- Text detection (PP-OCRv4, 4.7 MB, Apache-2.0 licence) is downloaded automatically the first time (it is shared
  with Pixane Video).

- Optional module of about **26 GB** (Apache-2.0 licence), added through **AI > Install the AI engine** ("Recover
  the background" box); 32 GB of RAM recommended. With 16 GB, choose the **light version** (box under "Recover the
  background" at installation, or Edit > Preferences > Artificial intelligence). With a graphics card of 16 GB or more, **maximum quality** is chosen
  in the same place, then *Install or complete the AI engine…* downloads it. The mode without a selection also uses **SAM 3.1** (already
  in the AI engine).

### Remove people (AI menu)
The AI (**SAM 3.1**) finds **each person** in the photo. A window shows them: **ticked** people (in red) will be
erased; **click a person** in the image (or their box) to tick or untick them. At first everyone is ticked except
the **main subject** (the person clearly larger than the others).
- **Erase the ticked people**: they are selected (with a small margin for shadows and hair), then **Erase**
  rebuilds the background behind them (the usual result window); **Recover the background** is used instead when
  it is installed. The people **kept** are not touched at all, even right next to an erased person.
- **Only select**: to complete the selection, for example a person the AI missed (**Object selection** tool,
  Shift + click), before running **AI > Erase**.

### Portrait retouch (AI menu)
The AI (**SAM 3.1**) finds the face, neck, eyes, eyebrows, lips and teeth (a few seconds), then an adjustment
window opens, with a **live preview** on the photo:
- **Smooth skin**: softens spots, redness and fine lines; outlines (nose, eyes), eyelashes and strands of hair stay
  sharp.
- **Keep skin texture**: puts the grain and pores back, to avoid a "plastic" look (80 % at the start: the skin
  stays natural).
- **Brighten eyes**: more sparkle and sharpness in the eyes.
- **Whiten teeth**: less yellow, a little brighter.
Applies to the chosen layer (inside the selection if there is one); every face found is retouched.

### Reduce noise, Sharpen, Restore an old photo (AI menu)
These three actions work on the visible image; if there is a **selection**, only its inside changes. Like the other
AI actions, the result goes into the chosen layer (Ctrl+Z undoes it).
- **Reduce noise (AI)**: removes grain (night or phone photos) and JPEG compression artefacts while keeping detail.
  **SCUNet** model (Apache-2.0, 72 MB). A few seconds. Two proposals: **Natural** (offered first: a little of the
  original grain is kept, so skin does not look waxy) and **Noise reduced** (all the noise removed).
- **Sharpen (AI)**: makes a slight blur sharper (edges, text, details): the photo is enlarged ×4 by RealESRGAN,
  which cleans it, then brought back to its size; Pixane Photo then gently enhances the edges (no halo, and the
  noise does not come back). On a very textured photo, the *Sharpen* filter (Filters menu) may be better. 15 to
  20 seconds.
- **Restore an old photo…**: the AI **redraws** the whole photo, removing scratches, stains, dust, creases and
  grain, and making contrast and faces sharper. The photo keeps **exactly its size and proportions**.
  - **Restore** keeps the **original colours**: a black & white or sepia photo stays so, a colour photo keeps its
    colours. The AI only provides the light and the details; Pixane Photo then puts back the original's tint.
  - **Restore and colourise** also adds natural colours to a black & white or sepia photo.
  - The result arrives in a **"Restored"** (or **"Restored and colourised"**) layer, and *Save as* as well as *Export
    for web* suggest a name that says so: `photo_restored.jpg`, `photo_restored_colourised.jpg`.
   Two proposals, about **2 minutes each**; *More proposals* asks for others. The AI may change
  small details (facial features, letters): compare carefully with the original (layer eye). **Flux Kontext dev**
  model (11.9 GB, FLUX.1 [dev] licence, **non-commercial** use), optional: *Flux Kontext* box in **AI > Install the
  AI engine…**.

### Sky, colours, lighting, depth (AI)
- **Select > Select the sky (AI)**: the AI (SAM 3.1) finds the sky and selects it, with a slightly widened and
  softened edge so the horizon line blends. Pixane Photo then refines the edge from the colours: the sky seen between the
  branches of a bare tree is selected too (and, with *Replace the sky*, the branches keep their colour). Then every tool works on that selection (adjustments, Fill…). A few
  seconds.
- **AI > Replace the sky…**: choose the new sky on **example thumbnails** (blue sky with a few clouds, big clouds, sunset, stormy sky, starry
  night, dawn). Pixane Photo selects the sky (clouds included), Flux Kontext redraws the photo with that sky, and **only the
  sky** is kept: the rest keeps its original pixels. Two proposals, about 2 minutes each. At the edge of a roof or a
  tree, the AI may leave a small shifted remnant: choose the best proposal, or retouch it (stamp, Erase). The sky
  stays selected: to match it, a colour adjustment on the rest of the photo (Select > Invert) often helps.
- **AI > Colorize**: adds natural colours to a black & white photo (without restoring it); with a selection, only
  inside it. Flux Kontext, two proposals, about 2 minutes each. The AI only provides the **colour**: the light and
  the details stay those of the photo (no face or detail changed), and the colour is applied to the whole image.
- **Select the sky**, **Replace the sky**: a title placed on the sky (cover) is not part of it: it stays sharp and whole, and the inside of its letters (O, A…) gets the new sky.
- **AI > Change the lighting…**: golden late-day light, soft studio light, strong light from the left or the right,
  backlight, night lit by street lamps, coloured neon lights, overcast; an example thumbnail for each (double-click:
  choose and start). With a selection, only inside it. Flux Kontext redraws the photo with that
  lighting, keeping the people and objects. Compare carefully: the AI may change small details. A proposal where
  the AI recomposed the image (reframed, title lost) is discarded automatically, for Colorize too.
- **Filters > Depth blur (AI)…**: like a camera's background blur. The AI computes the distance of each point (a few
  seconds); a window shows that map (light = near, dark = far): **click what must stay sharp** (at first: the
  nearest thing). **Blur** sets the strength, **Sharp zone** the depth kept sharp around the point. **Keep the
  whole subject sharp** (ticked at first): subject detection fixes what the map wrongly puts far away, for example a
  grey jacket in front of a grey wall. **Do not blur what is nearer than the sharp point**: only useful when you
  click something far away (otherwise nothing is in front, the box changes nothing). **Titles placed on the photo** (cover) stay sharp. **If the AI gets it wrong**: choose *Brush: keep sharp* or *Brush: make blurred* and paint on the map
  (green = sharp, red = blurred; *Brush size*; *Clear the brush strokes*). Live preview on the photo; applies to the chosen layer (inside the
  selection if there is one). **Depth Anything 3 Small** model (137 MB, Apache-2.0), optional: *Depth blur* box when
  installing Pixane Photo, or in **AI > Install the AI engine…**.

### Let an AI assistant control Pixane Photo

An AI assistant (Claude Code, Claude Desktop or another **MCP**-compatible program) can edit the photo for you:
"brighten the photo a little, crop it square around the face, add the text Happy birthday at the top, then save it
as a JPEG on the desktop".

**Which assistants?** Not only Claude: Pixane Photo uses **MCP**, an open protocol.

| Assistant | Connection to Pixane Photo |
|---|---|
| **Claude Code**, **Claude Desktop** (Anthropic) | in one click |
| **Codex** (OpenAI), **Gemini CLI** (Google), **LM Studio** (AI on your PC) | in one click too; set up according to their documentation, not yet tried in real use |
| **Cursor**, **VS Code** with GitHub Copilot | by hand, with **Copy the setup text**; compatible according to their documentation, not yet tried with Pixane Photo |
| Any other program that accepts a local MCP server ("stdio") | by hand, in the same way |

An assistant used only in the browser (the ChatGPT website, for example) cannot connect directly: Pixane Photo can only be
reached from your own computer.

For **Codex**, **Gemini CLI** and **LM Studio**: **Connect to…** buttons in the Preferences, then restart the assistant. The
rest of its configuration is kept, with a copy ending in `.avant-pixane`. In LM Studio, then turn on
`pixane-photo` in the tools of the conversation, with a model that can use tools.

- **The easiest way: AI > Open Claude Code (control Pixane Photo)**. Claude Code opens in a terminal, already connected:
  describe the retouching you want. If it is not installed, Pixane Photo offers its installation page.
  It always opens in the same folder, whatever image is open, and finds its memory and conversations there:
  *Documents\Pixane Photo*, or the one chosen in **Preferences > Artificial intelligence > Claude Code folder**.
- **Connect once and for all**: **Preferences > Artificial intelligence**, buttons **Connect to Claude Code** and
  **Connect to Claude Desktop** (then restart the assistant). The **Let an AI assistant control Pixane Photo** box is
  ticked at the same time; untick it to cut everything off. The installer offers it too (*Connect Pixane Photo to the AI
  assistants* box). For another MCP-compatible assistant: **Copy the setup text** and follow it.
- The **AI assistant** badge, at the bottom right, shows the status: grey (not connected), blinking orange (connecting),
  green (connected, with its name, and the time of its last action in the tooltip), red (problem explained in the tooltip).
- Pixane Photo must be open. The connection only works **on this computer** and is protected by a random key. Pixane
  Photo sends nothing over the Internet; what you tell the assistant follows the rules of the assistant you chose.
- The assistant can: read the image (size, layers, selection), **look** at it, open an image or create one, select
  (all, rectangle, ellipse, invert), crop, resize, rotate, flip, apply **adjustments** and **filters**, add and set
  layers, add a **text**, use the AI tools that need no window (select subject, remove background, Upscale, reduce
  noise), undo and export a copy. For **Erase**, **Recover the background**, **Fill**, **Extend the image**, **Edit
  with an instruction**, **Colorize**, **Sharpness** and the **Upscale of a layer**, the proposals window opens and **the assistant chooses by
  itself**: it looks at all the proposals, checks the details at 100 %, keeps the cleanest, or asks for more (or for
  variants of one proposal). If you tell it "I will choose", it lets you choose in the window.
- **Its way of working**: it uses **Pixane Photo's own tools first** and looks at the result. If it is still not clean
  enough, it can do better with its own means on your PC (Claude Code, for example, with a small program), then it
  brings the result back into the image **as a layer**: it can still be undone (Ctrl+Z) and it tells you what it did.
  It never changes your original files.
- **For a series of images** (a folder of covers, for example), it can **save each result as a Pixane Photo project**
  (.piximg: layers and texts kept editable) then **close the image** before the next one. It never replaces an existing
  file unless you ask it to.
- While an AI computation runs, it can still **look** at the image and its state. The proposals window only appears
  once all the proposals are ready, with "the AI assistant is choosing" in its title: you have nothing to do in it.
- **Show it a defect** with the **Mark** tool: it reads the place and your note, fixes it, then removes the mark.
- It can **continue a background without AI**, look at a **view that amplifies joins** almost invisible to the eye, place a **sharper
  version** of the same photo on a wide but soft one (position, scale and colours set by themselves), and find the **fonts closest** to
  the letters of a title.
- It can **recover a title** of the image as a vector layer, and look at the image **at the size of a thumbnail**.
- It can **stop an AI computation** in progress, and **reload** an image whose file was rewritten by another program. It
  never saves over such a file without asking you or reloading it first.
- If the font asked for does not have the wanted weight on your PC (for example Montserrat installed without a "Bold"
  file), it is told so and picks a weight that exists.
- **Titles sharp at any size**: it can give a text an outline, a shadow, a rounded box (banner), curve it or put it
  along a line (diagonal, wave); put a **layer style** on any layer (outline, shadow, **3D extrusion**, glow, bevel,
  gradient, ready-made styles); draw a **rounded rectangle** with a fill and an outline of different colours, a star or
  a polygon; import an **SVG as a vector layer**. Everything stays editable, and you can then enlarge these layers
  (Ctrl+T) without losing sharpness.
- For texts, it knows the **weights** of each font (Light, Regular, Medium, Bold…) and can aim at an exact **capital
  height**. For a square cover placed in a 16:9 image, it can **continue the layer up to the edges** without changing
  the image size.
- It also works **layer by layer**: transform a layer (size, place, rotation, flip, like Ctrl+T; "all visible" or
  "fill the image"), **Upscale a single layer** then bring it back to the image's proportions, change the **canvas
  size** without stretching, **edit an existing text** (font, size, colour, letter spacing, line spacing, alignment),
  delete, move up, move down or rename a layer, **import an image** as a layer, **copy a layer** to another open
  image, draw a line, a rectangle or an ellipse, look at an **area at 100 %** or at one layer alone. It knows the list
  of your fonts.
- While it works (and for 10 minutes after), the "File changed… Reload it?" question waits: it no longer blocks it when you are
  away. With two Pixane Photo windows, it controls the last one opened; if you close it, it finds the other one by itself.
- It can **mix** several proposals (the left of one, the right of another, an area of a third one).
- **Everything stays under your control**: each change goes into the history (Ctrl+Z) and into the **Assistant
  changes** panel. **Keep** accepts them all; **Refuse all** puts the image back as it was before the first change
  (Ctrl+Y brings them back if you change your mind).

---

## 6. Layers

An image can have several **layers**, stacked like transparent sheets: the top one is in front.
An opened photo has a single layer, "Background".

### Pixels outside the canvas

As in Photoshop, a layer can be **larger than the canvas**: an image pasted at full size, an element pushed to the
edge with Move or enlarged with Ctrl+T. What extends beyond **is not visible, but is never cut off**: you can bring
it back, shrink it, show it again.
- **Move**, **Transform (Ctrl+T)**, the handle frame, **Canvas size**, **Image size**, **rotations** and
  **flips** work on the whole layer. The handle frame also shows what extends beyond.
- **Merge** (Ctrl+E) on layers of different sizes keeps the size of the largest one: what extends beyond from each
  layer is combined, nothing is cut off.
- The **brush**, the **eraser**, the **filters** and the AI only change what is inside the canvas; the part
  outside stays as it is.
- **Image > Reveal all**: the canvas grows just enough to show everything that extends beyond (Ctrl+Z to undo).
- Saved in **.piximg**, **PSD** and **ORA** (Photoshop, Krita and GIMP read it back). JPEG, PNG… only save the
  canvas. **Crop** and **Flatten** delete what extends beyond.

### The Layers panel
| Element | Purpose |
|---|---|
| **List** | The top layer is at the top. Click a layer to select it (it is highlighted) |
| **Eye** | Show / hide the layer (handy to compare before / after an AI edit) |
| **Thumbnail** | Preview of the layer, shaped like the image; the grey checkerboard shows transparent parts |
| **Name** | Double-click the name to rename; double-click elsewhere on the row: layer style |
| **Opacity** | Transparency of the selected layer, from 0% (invisible) to 100%; shown under the name when < 100% |
| **Padlock** (right of the name) | Locks the layer to protect it: it can no longer be erased, deleted or merged, and its opacity is fixed; Flatten is disabled while a layer is locked. AI actions are refused with a message: Erase and Fill if the selected layer is locked, Expand and whole-image Upscale if any layer is locked (they change the size of every layer), layer Upscale if that layer is locked. It can still be hidden, renamed and moved up / down. The open padlock is discreet, the closed padlock clearly visible. The lock is kept in .piximg and .ora files |
| **Drag a layer** | Change its place in the stack with the mouse: grab the row (on the name) and drag it up or down; an **orange line** shows where it will go. Dropped just below a layer of an open group, it enters the group; a group moves with its layers. A single Undo step |
| **Blend mode** (list at the top of the panel) | How the layer mixes with what is below (see below) |
| **Mask thumbnail** (right of the thumbnail) | The layer's mask, if it has one. Click: you paint the mask (orange frame); click the layer thumbnail: you paint the pixels again. Shift+click: disable / enable the mask (crossed in red) |
| **Ctrl+click** on a layer | Adds it to the chosen layers (or removes it): you can choose several, they are highlighted in blue |
| **Shift+click** on a layer | Chooses all the layers between the active layer and this one |
| **Right-click** | Layer menu: rename, duplicate, delete, merge, flatten, group, style, mask, show / hide, lock, new layer. With several chosen layers: **Merge the chosen layers**, delete, show or hide them |

### The buttons (left to right)
| Button | Action |
|---|---|
| **New layer** | Adds an empty layer above the selected layer (Ctrl+Shift+N) |
| **New group** | Creates a folder of layers (Ctrl+G puts the chosen layers in a group) |
| **Mask** | Adds a mask to the selected layer (from the selection if there is one) |
| **Adjustment** | Menu: new adjustment layer (Levels, Curves, Colour balance, Black & white, Vibrance, Image adjustments) |
| **Duplicate** | Copies the selected layer (Ctrl+J); a group is copied with its layers |
| **fx** | Layer style (see below) |
| **Move up / down** | Changes the layer's place in the stack; enters an open group, leaves it at the edge; a group moves with its layers |
| **Merge** (Ctrl+E) | Several chosen layers: combines them into one (in place of the top one, with its name). Only one: combines it with the one below (opacity, mask and mode applied). Refused for a locked layer, a group or an adjustment layer |
| **Flatten** | Combines all visible layers into a single "Background" |
| **Delete** | Deletes the selected layer, or all the chosen layers (a group: with its layers) |

### Blend modes
The same as Photoshop, sorted by family: **Normal**; **Darken**, **Multiply**, **Colour burn** (darkening);
**Lighten**, **Screen**, **Colour dodge**, **Linear dodge (Add)** (lightening); **Overlay**, **Soft light**, **Hard
light** (contrast); **Difference**, **Exclusion**; **Hue**, **Saturation**, **Colour**, **Luminosity**. Examples:
*Multiply* for a shadow or dark texture, *Screen* for a glow, *Overlay* for a paper texture, *Colour* to tint. Kept
in .piximg, .ora and .psd files.

### Layer masks
A mask **hides part of a layer without erasing it**: black = hidden, white = visible, grey = half. You can always go
back by painting white.
- **Layer > Layer mask**: *Add: reveal all*, *Add: reveal selection*, *Add: hide selection*; *Paint mask / pixels*
  (Ctrl+\); *Disable mask*; *Invert mask*; *Mask to selection*; *Apply mask* (into the pixels); *Delete mask*.
- **Painting the mask**: select it (click its thumbnail), then use the **colour brush** (black hides, white
  reveals, grey half), the **layer eraser** (hides), the **gradient** (gradual fade, for example to blend two
  photos) or the paint bucket. Adjustments and filters also work on the mask.
- Example: *Remove background* then a mask rather than an eraser: a bit of the subject cut by mistake comes back by
  painting white.
- Masks follow the layer (Ctrl+T, crop, image size, Upscale) and are kept in .piximg, .ora and .psd.

### Groups
A **group** puts several layers in a folder: you can hide, move, duplicate or delete them all at once, and give the
group an opacity, a blend mode and a mask that apply to everything inside.
- **Ctrl+G** (Layer > Group layers): puts the chosen layers (Ctrl+click or Shift+click in the panel) in one new
  group, placed where the topmost one was; they keep their order. A chosen group goes in with everything inside it.
  With a single chosen layer: that layer alone. **Ctrl+Shift+G**: ungroups (the layers stay).
- **Move a group**: choose the group, then the Move tool (V), with the mouse or the arrows: all its layers move
  together (a single Undo step). Same for several chosen layers (Ctrl+click).
- **Dashed frames**: every **text** (even entirely inside the image) and every layer **sticking out of the image**
  (image, shape…) has a frame showing where it is, with any tool, even when it is not chosen: grey for the other
  layers, in colour for the chosen layer.
- **Layer > Rasterize** (also on right-click): *Text*, *Shape, brush, fill*, *Layer style* (the effects become
  pixels), *Smart object* (its best version and its editable filters are forgotten) or *Entire layer* (all at once). The layer becomes an
  ordinary image; Undo goes back.
- The arrow left of the group **collapses** or **expands** it. Layers inside a group are indented.
- Move up / down takes a layer into an open group, or out of it.

### Quick access bar
A 2nd row of buttons under the top bar, always there whatever the tool: Transform (Ctrl+T), rotate the image 90°
left / right, flip the whole image, Group / Ungroup, flip layer, Align (6) and Distribute (2). Each button's tooltip
says what it does. **View > Quick access bar** hides or shows it (hidden: Align and Distribute come back in the Move
tool bar).

**To your liking**: **View > Customize the quick access bar…** (or right-click the bar): on the left all the menu
commands, on the right those of the bar in order. **Add →** (or double-click) puts the chosen command in it,
**← Remove** takes it away, **Move up / Move down** changes its place, **Add a separator** separates groups,
**Default** brings back the original bar. The choice is kept, even when changing language. Each command has its own
icon: the bar only shows icons, the name appears when the mouse goes over it.

### Align, distribute, flip layers
In the **Layer** menu and in the **quick access bar**. Pixane Photo uses
what the layers really contain (without the transparent space around). A chosen group moves as one block; locked
layers do not move; a single Ctrl+Z undoes.
- **Align**: left edges, horizontal centers, right edges, top edges, vertical centers, bottom edges. **Several chosen
  layers**: they align with each other (e.g. "left edges": on the leftmost one). **A single layer**: it aligns to the
  **selection** if there is one, otherwise to **the image** (e.g. horizontal + vertical centers = centered in the
  image).
- **Distribute** (3 or more chosen layers): horizontally or vertically, the first and last stay in place; the others
  are placed so that the space between neighbours is the same everywhere.
- **Flip layer**: horizontal (left ↔ right) or vertical (top ↔ bottom). A single layer flips in place (with a
  selection: only the selected part). Several layers or a group flip together, as one drawing. A flipped text
  becomes an image. (Image > Flip flips the whole image, all layers.)

### Adjustment layers
An **adjustment layer** applies an adjustment (Levels, Curves, Colour balance, Black & white, Vibrance,
Image adjustments) to **everything below it**, without touching the pixels: you can edit it (double-click it, or
**Layer > Edit adjustment…**), hide it (eye), lower its opacity or delete it at any time.
- **Layer > New adjustment layer**, or the panel's **Adjustment** button. If there is a selection, it becomes the
  adjustment layer's mask (the adjustment only applies there).
- Inside a group, it only adjusts the group's layers below it.
- Kept as is in .piximg; in .ora and .psd it becomes an image layer (the result).

### Fill layers
**Layer > New fill layer** (or the Layers panel's **Adjustment** button, at the top of the list): a layer that
covers the whole sheet with a **solid colour**, a **gradient** or a **pattern**, and stays **editable**
(double-click it).
- **Gradient**: linear, radial, angle, reflected or diamond style; **Angle**, **Scale**, **Invert**. At first: from
  the paint colour to white.
- **Pattern**: a pattern from the library, at the scale you want.
- If there is a selection, it becomes the layer's **mask** (the fill only shows there).
- It is redrawn when the sheet changes size (image size, canvas size, crop…); kept in .piximg; in .ora and .psd it
  becomes an image layer. *Convert to image* (right-click) freezes it.

### Harmonize a composite (Layer > Harmonize with the background…)
An object pasted from another photo often clashes: colder light, weaker blacks… Choose its layer (the cut-out
object, with transparency around it, above the photo): it takes on the light of the photo around it.
- **Light (blacks and whites)**: the same blacks and whites as the surrounding photo.
- **Light colour**: the same light tint (measured on the bright parts: a red shirt placed on grass does not turn
  green).
- **Soften the edge**: a softer edge, towards the inside of the object.
Live preview, one step in Undo.

### Layer style: shadows, outline, glow, bevel… (Ctrl+Alt+F)
**Effects added to the layer**, always editable: the layer's pixels are not touched. To open it: **double-click** a
layer (anywhere but on its name), the **fx** button in the panel, or **Layer > Layer style…**. The photo shows the
result live; **OK** keeps the style (a single step in Undo), **Cancel** puts everything back.

| Effect | What it does |
|---|---|
| **Drop shadow** | Offset shadow under the layer. **Realistic shadow** box: sharp near the object, blurrier further away, like a real shadow |
| **Inner shadow** | Shadow inside the edges (carved look) |
| **Outer / inner glow** | Colour halo around the layer, or from its edges (or centre) inwards |
| **Outline** | Line around the layer: outside, centre or inside, any thickness |
| **Bevel and emboss** | Adds volume: inner bevel, outer bevel or emboss; up or down; light altitude |
| **Colour overlay** | Covers the layer with a colour (Normal, Multiply, Screen, Overlay modes) |
| **Gradient overlay** | Covers the layer with a linear or radial gradient, any angle and scale; click the gradient to open the gradient editor (several colours, opacity) |
| **Pattern overlay** | Covers the layer with a repeated pattern from the library (mode, opacity, scale 10 to 1000 %) |
| **Ground shadow** | For a cut-out object: shadow lying on the ground, in perspective, sharp at the base and blurred at the end. **Drag the round dot on the photo** to choose its direction and length |
| **3D extrusion** | Solid depth behind the layer, for cartoon "3D" titles: depth, direction, colour near the letters and colour at the back (a gradient from one to the other). **Start from the stroke** box: the depth also follows the outside outline |
| **3D material** | Letters or shapes in **stone, marble, brushed metal, gold, wood, rust** or **blood**: relief, rounded edge, edge wear, thickness, light. Computed by Pixane Photo, without AI. **Size of the details**: about a third of the letter height. **Variant**: another pattern of the same material. **Tint**: another colour, with the same details |

- **Ready-made styles** (at the top): Soft shadow, Realistic shadow, Ground shadow, Sticker, Black outline, Outline
  only, Neon, Gold, Chrome, Emboss, Engraved, Fire, Candy, Glass, Long shadow, Double outline, Rainbow, Glitch,
  80s retro, Silver, Ice, Comic book, 3D text, Golden 3D text, Stone, Marble, Metal, Solid gold, Wood, Rust, Blood, 3D title (outline, extrusion and shadow). Thumbnails are computed **on your layer**. One
  click tries it, then every effect can still be adjusted.
- **Last style remembered**: on a layer without a style, the window opens with the last style validated with OK
  (**Remove all**: start from scratch; **Cancel**: nothing changes). An added effect takes its last settings.
- **The same effect several times** (two outlines, three shadows…): ⧉ button. The first in the list is in front.
  ▲ / ▼ change the order, ✕ deletes, the tick box turns an effect off without losing it.
- **Fill**: opacity of the content only, effects stay. At 0%: only the outline or shadow remains (outlined text,
  glass…).
- **Same light** (ticked by default): all layers share one light; changing its angle on one layer changes it
  everywhere.
- **Save this style…**: it joins the ready-made styles (right-click it to delete it).
- Effects **follow the layer**: Ctrl+T, Image size and Upscale enlarge or shrink them with it. They also follow an
  edited text or a moved layer.
- **Layer** menu: **Copy style** / **Paste style** (onto another layer), **Remove style**, **Merge style into pixels**
  (to erase or paint the layer with its effects).
- **Copy the material of a logo** (chrome, gold, chalk, fire…): draw a frame around the logo, or select its shape, or choose
  its cut-out layer, then **Layer > Copy the material of a logo**: the selection shows what was taken (correct it with the
  selection brush and copy again if needed). Then choose your text or shape layer, even in another picture, and **Layer >
  Paste the material on this layer**. The **real pixels of the logo** are placed on your letters, following the edges, the
  relief and the height (the reflection of a chrome stays in place), without AI, in a few seconds. The result is a new
  layer; yours is kept, hidden below. Better with a large clean logo and letters of similar thickness.
- Saving: in **.piximg**, styles stay editable. In **.psd** and **.ora** they are merged into the pixels (visible in
  Photoshop, Krita, GIMP, but no longer editable). Styles of an opened PSD are imported and stay editable (see chapter 2).
- Merge and Flatten also put the effects into the pixels.

### Layer eraser (G)
Erases the pixels of the **selected layer** with the round brush (size: "Size" slider or `[` `]`).
Example: an AI edit that worked except along one edge → select its layer and erase that edge; the original
photo shows through underneath. Erased areas of a single layer appear as a checkerboard.
Not to be confused with the **Selection eraser** (E), which only affects the red of the selection.
On a locked layer, the eraser does nothing and a message at the bottom of the window says so.

All layer actions can be undone with Ctrl+Z (changing the selected layer does not count).

---

## 7. Text

**Text** tool (key **T**, "T" icon in the toolbar). The **Text** panel opens on the left.

### Writing, moving, rotating
- **Text panel width**: drag its right edge with the mouse to widen it; the width is remembered.
- **Click on the photo**: a new text "Text" appears at that spot, on **its own layer**.
  Just type: the suggested word is replaced. The panel's box accepts several lines (Enter).
- **Click on an existing text**: it is selected and its settings are shown; it can be edited at any time,
  even after saving as **.piximg** and reopening.
- **Double-click** a text on the photo (with any tool) or a **text layer** (outside its name): the Text tool opens on
  that text, ready to type. The style (fx) of a text layer stays on the **fx** button of the Layers panel.
- **Click by mistake**: **Ctrl+Z** removes the new text (as long as nothing was typed; otherwise it first undoes the
  typing).
- The text is applied **as you go**: nothing to confirm.
- **Choose letters on the photo**: drag over the text's letters (as in the panel's box); **double-click** a word:
  the whole word. The chosen letters are highlighted and are set as in the box.
- **Move the text**: drag its **dashed edge**, or **Ctrl + drag** anywhere on the text (also with the Move tool, V).
- **Round handle** above the frame: rotate the text (**Shift**: in 15° steps), or the *Rotation* box.
- The layer name follows the first line of the text (as long as you have not renamed it yourself).
- With no text selected, the panel settings are used for the **next** text; Pixane Photo also remembers the last
  style used (font, colour, effects…). The size of a new text is calculated from the photo.

### Panel settings
| Setting | Effect |
|---|---|
| **Font** | All fonts installed in Windows. The list shows each font **with the beginning of your text** (or of the part selected in the box), otherwise "Aa Bb Cc 123". Hovering over a font **applies it at once to the text on the photo** so you can see the result; closing the list without choosing puts it back as before. Above it: **Style** (All, Serif, Sans serif, Handwriting, Decorative, Monospaced: only fonts of that style, read from each font; a few decorative fonts may be misfiled) and **List** (Small, Medium, Large: size of the list and preview), remembered |
| **Size** | Letter height, in pixels of the photo |
| **Colour** (swatch) | Letter colour, with transparency (alpha channel). While choosing, **the text on the photo shows the colour**; Cancel puts it back (same for outline, shadow and background) |
| **B / I / U / S** | Bold, italic, underline, strikethrough |
| **Alignment** | Left, centred, right (for several lines), **justified** (text in a box: lines stretched to both edges) |
| **Letters** | Space added between letters, as a % of the size (negative = tighter letters) |
| **Lines** | Space between lines, × the letter size |
| **Rotation** | Angle in degrees |
| **Curve** | Text on an arc: positive = arch, negative = dip, 360° = full circle |
| **Width / Height** | Stretch or squash the letters (100% = normal) |
| **Case** | As typed, ALL CAPS, all lowercase, Small caps, First Letter Capitalized (the typed text does not change: you can go back) |
| **Position** | Normal, **superscript** (m², 1st) or **subscript** (H₂O): smaller letters, raised or lowered |
| **Baseline** | Raise (positive) or lower (negative) letters, in % of the size |
| **Kerning** | *From the font*: spacing corrected between some pairs (AV, To…); *None*: raw spacing |
| **Here** | Manual kerning between the two letters around the cursor, in thousandths of the size (also **Alt+arrows** in the box, **Ctrl+Alt+arrows**: 5 times more) |
| **Ligatures, Fractions, Oldstyle figures** | Font options (OpenType): joined fi/fl, 1/2 → ½, figures of varying heights. No effect if the font lacks them |
| **Smooth edges** | Unchecked: sharp, pixel-by-pixel edges (for pixel art or small text) |
| **Strengthen edges** | 0 to 100%: crisper, slightly stronger letters, without jagged edges (mostly for small text) |
| **Vertical text** | Letters one below the other; each line becomes a column (right to left) |
| **Text in a box** | Lines wrap by themselves at the **box width**; **box height**: what overflows is hidden (0 = auto: fit the text) |
| **Indent / Between paragraphs** | Indent of the first line of each paragraph; space added between paragraphs (% of the size) |
| **Warp** | Like Photoshop's "Warp Text": Arc, Arc Lower / Upper, Arch, Bulge, Flag, Wave, Fish, Rise, Fisheye, Inflate, Squeeze, Twist. **Bend**: -100 to 100%; **Horiz. / Vert. distortion**: perspective effect |
| **Outline** | Line around the letters: colour and thickness |
| **Drop shadow** | Colour, distance, direction (0° = to the right, 90° = down) and blur |
| **Background** | Coloured rectangle behind the text: colour, margin and corner rounding |

Effect sizes (thickness, distance, blur, margin, rounding) are a **% of the letter size**:
they stay in proportion when you change the text size.
**Transparency** of the whole text: **Opacity** slider in the Layers panel.

### Change only some letters
**Select letters in the panel's text box** (with the mouse or Shift+arrows): they are **highlighted on the
photo**, and font, size, colour, bold, italic,
underline, strikethrough, letters, width, height, case, position and baseline change **only for them** (a line under
the box reminds you). Example: one word in red, a "2" as subscript.
Without a selection, a setting changes **the whole text**, letters with their own style included. Letters typed
afterwards take the style of the one before them.

### Text on a path, glyphs, styles
- **Text on a path**: **Draw a path** button (Layout part), then drag on the photo: the text follows the line you
  draw (it is smoothed). **Start**: where the text begins along the path; **Remove**: the text becomes straight
  again. The path follows the text when you move or rotate it; it is shown dotted.
- **Glyphs** (**Ω** button next to the size): all the characters of the font (symbols, arrows, accented letters, ½,
  ©, emojis…). One click inserts the character at the cursor; the recently used ones stay at the top. Search by
  name (*arrow*, *heart*, *euro*) or by code (*U+2192*).
- **Text styles** (bottom of the panel): **Copy** remembers the font, colour, effects and settings of the text;
  **Paste** gives them to another text (its text and position do not change). **+** saves the style under a name;
  it stays in the list for next time (choosing one applies it); **−** deletes one.

### Spelling, hyphenation, find and replace
- **Spelling**: in the Text panel's box, misspelled words are **underlined in red**. **Right-click** on an
  underlined word: the suggestions (missing accents, swapped, extra or missing letters, words stuck together),
  *Ignore* (until Pixane Photo is closed) or *Add to the dictionary* (kept for good).
- **Language** (Paragraph part): the language of the text, for spelling and hyphenation; *Pixane Photo's language* by
  default. French and English.
- **Hyphenation** (text in a box): long words are split at line ends, with a hyphen, following the language's
  rules. When justified, a line with a single word stays on the left (its letters are not spread).
- **Option** (box in the installer, with the choice of languages, or **View > Spelling and hyphenation**): unticked,
  nothing is underlined or split. **View > Spelling languages…**: tick or untick a language; a language that is not
  installed is downloaded after you agree (LibreOffice dictionary: French 1.4 MB, English 0.6 MB), into
  %LOCALAPPDATA%\Pixane\dictionnaires.
- **Find and replace** (**Ctrl+H**, Edit menu): in all the texts of the image. *Next* chooses the text and selects
  the word in the panel; *Replace*, *Replace all* (a single Undo step); *Match case*, *Whole word*. Letters with
  their own style keep it. Locked texts are not changed.

### Smart object: editable filters and adjustments
To be able to change a filter or an adjustment **later** without damaging the photo:
1. Choose the layer, then **Layer > Smart object > Convert to smart object** (nothing changes on screen; in Layers,
   the layer is marked "smart object").
2. Use **Image > Adjustments** and **Filters** as usual, without a selection: each one is added to the layer's list
   instead of changing its pixels.
3. **Layer > Smart object > Editable filters…** shows the list, in the order they apply:
   - **untick** to hide a filter (the photo is recalculated at once);
   - **double-click** or **Edit…** reopens its settings with their values, with a live preview of the whole object;
   - **Move up / Move down** changes the order; **Delete** removes it.
   Each change is one Undo step.

Moved, resized, rotated, flipped or the image enlarged: the **original pixels** follow (without loss, even when
reduced then enlarged again), then the filters are recalculated. With a **selection**, Pixane Photo asks: *Yes* = on
the whole layer (editable), *No* = in the selection only (the layer becomes an image). A brush stroke, the eraser or
the AI also turn it into an ordinary image (a message says so; Ctrl+Z to go back); **Layer > Smart object > Convert
to image** too. The smart object is kept in the **.piximg** file.

### A photo inside the letters (clipping mask)
As in Photoshop: put the photo (or a texture, a gradient…) **on a layer just above the text**, then **Ctrl+Alt+G**
(Layer menu > *Clipping mask*, or right-click on the layer). The photo is now only visible **inside the letters**;
the text stays editable (text, font, size…) and the photo can be moved. In the Layers panel, the clipped layer is
indented with an arrow ↳. Ctrl+Alt+G again: removed. Works with any layer (not only a text). Kept in .piximg and
.psd; in .ora it is merged into the pixels.

### Good to know
- Every change can be undone with Ctrl+Z; typing several letters is undone in one go.
- **Expand** and **Upscale** keep texts editable: they are shifted or redrawn sharp at the new size.
- The **Layer eraser** on a text turns it into an image (a message says so; Ctrl+Z to go back).
  So do **Merge** and **Flatten**.
- A text on a **locked** layer can be neither moved nor edited.
- To keep texts editable, save as **.piximg** (in an .ora file, they become images).

---

## 8. Crop, paint, retouch

The manual editing tools, as in Photoshop. Everything can be undone with **Ctrl+Z**; a **locked** layer is
protected. Tools sharing a button (small triangle) are chosen by **right-clicking** the button.

### Crop (C)
1. Drag a frame on the photo: the part kept stays bright, the rest is darkened, and a rule-of-thirds grid helps
   place the subject. The size of the result is shown below the frame.
2. Adjust it: the **handles** (corners and middles of the sides) change its size, dragging **inside** the frame
   moves it. The frame never goes beyond the photo (to enlarge, see *Expand image*).
3. **Aspect ratio** (top bar): *Free*, *Same as the photo*, 1:1, 4:3, 3:2, 16:9, and the same in portrait.
4. **Enter**, double-click inside the frame or the **Crop** button: done. **Esc** or **Cancel**: the frame goes
   away without changing anything. What is outside the frame is deleted, including what already extended beyond
   the canvas (as in Photoshop).

All layers are cropped together; texts stay editable. **Selection > Crop to selection** menu: keeps the smallest
rectangle containing the selection.

### Colour brush (P)
Paints on the **layer chosen** in the Layers panel (tip: an empty layer above the photo lets you correct without
touching the photo).
- **Colour**: swatch in the top bar. **Alt+click** on the photo picks the colour at that spot (eyedropper).
- **Size** (or `[` and `]`), **Opacity** (100% fully covers, less lets what is below show through) and **Hardness**
  (100% sharp edge, 0% very soft edge).
- Going over the same spot during one stroke does not darken the colour; a new stroke does.

#### Swatches
The **SWATCHES** panel (tab next to History): **one click** on a colour makes it the paint colour. From top to bottom:
- **Colour wheel**: the ring sets the hue, the square in the centre the saturation (left to right) and the lightness
  (top to bottom). The code (#RRGGBB) is shown below; **+ Add to swatches** puts it in *My colours*.
- **Harmonies and shades**: 9 shades of the paint colour (dark to light), its complementary, analogous, triad, split
  complementary and square colours. They change with the chosen colour.
- **Image colours**: the main colours of the open photo, updated when it changes. Handy to match a text with the cover.
  **Add all** puts them in *My colours*.
- Right-click a colour of a group: **Add to “My colours”**. Each group folds with a click on its title.
- **My colours**: your saved colours. **+** adds the paint colour; **−** removes the chosen one; right-click: *Rename*,
  *Remove*.
- **…**: **Import** Photoshop (.aco) or GIMP (.gpl) swatches, **Export** as .aco (for Photoshop), **Restore the starting
  colours**.
- The swatches also appear under "Custom colors" in the colour windows.

#### Editable brush layer
**Editable layer** box in the top bar (unchecked at first). When checked, the first brush stroke creates a **brush
layer** above the chosen layer (the photo is not touched), and the following strokes go into it too. This layer
keeps the **path** of each stroke, not just its pixels:
- **even later**, select it in the Layers panel with the colour brush: the top bar shows its settings; changing the
  **colour**, **size**, **opacity**, **hardness**, **rotation** (↻) or **brush shape** (and its Settings…)
  **redraws all its strokes**. Each change can be undone with Ctrl+Z;
- **moving** it, transforming it (Ctrl+T, without a selection), rotating or flipping the image, changing its size,
  cropping, Expand, Upscale: it **stays editable** (the strokes are redrawn sharp);
- a brush layer has **one setting for all its strokes**: for another colour kept separate, choose another layer (or
  the photo) before painting, and a new brush layer will be created;
- the **eraser**, a filter, the AI, the paint bucket… turn it into an ordinary image layer (a message says so; Ctrl+Z
  to go back). Right-click on the layer > **Convert to image** does it too;
- it is kept in **.piximg** files; in a PSD, PNG, JPG… it is saved as an image. In the Layers panel, it is marked
  "editable brush".
Box unchecked: you paint directly on the chosen layer, as before.

### Shaped brushes: the library (like Photoshop, Krita)
The colour brush (and masks), the **layer eraser** and the **selection brush** can take a **shape**: chalk, pencil,
grass, leaves, watercolour, splatters… Each tool keeps its own choice.
- **To paint normally**: the **Colour brush** (key **P**; it shares its button with the layer eraser, the gradient
  and the paint bucket: right-click the button to choose it). Key B is the *selection* brush, which does not paint.
- **Brush** (top bar): opens the library. Groups on the left, thumbnails on the right; double-click to choose.
  **Plain round** goes back to the usual round brush (its hardness is set in the top bar).
- **Size**: up to **5000 px** (progressive slider, or type the value; [ and ] keys). **Rotation**: the **↻** box
  next to Brush (arrows: 15° per step, or type the angle).
- In the library, the **Thumbnails** slider enlarges the thumbnails; on the right, a **large preview** of the chosen
  item (patterns at their real size, to see their grain).
- The groups, in order:
  - **Ready-made styles**: one click chooses the shape **and** its settings: Pencil, Charcoal, Chalk, Ink (pen),
    Felt-tip pen, Calligraphy, Watercolour, Oil paint, Palette knife, Dry brush, Airbrush, Spray can, Foliage,
    Grass, Stars and glitter, Clouds and smoke, Splashes. You can then fine-tune them with **Settings…**; choosing
    another brush after a style restores the default settings;
  - **Basic**: everyday brushes: hard round, soft round, airbrush, square, flat, chisel;
  - then Krita's brushes **by family**: Pencil and charcoal, Paint, Nature, Effects, Textures, Shapes;
  - finally the files you have added.
- **Shipped with Pixane Photo**: 235 brushes and 87 patterns (Krita resources, CC-0 licence), plus the basic brushes and
  the ready-made styles.
- **Add files…**: Photoshop brushes (**.abr**), GIMP and Krita brushes (**.gbr**, **.gih**), Krita bundles
  (**.bundle**), or a plain image (black paints; a colour image keeps its colours). Each file becomes a group;
  **Remove this group** takes it away. Brushes are stored inside Pixane Photo: the original can be moved or deleted.
- **Storage**: each added brush and pattern is stored separately, **at its original size with no loss of quality**
  (PNG), along with its thumbnail. Pixane Photo only opens the brush you use: even an .abr over 1 GB opens **without
  waiting** (library, brush settings, start-up), and takes less space (1.7 GB → 0.86 GB for a large .abr). Adding a
  very large file takes the time to store it (about 3 minutes for 1.7 GB).
- Brushes added **with an earlier version** are stored this way **once**, in the background, at the first start
  (message in the status bar); Pixane Photo stays usable meanwhile.
- An “animated” brush (.gih: grass, leaves…) has several shapes that alternate along the stroke.
- **Settings…** (a dot “•” shows when a setting is changed), with a stroke preview:
  - **Shape**: spacing between dabs, angle (or “angle follows the stroke”, like a pen), roundness;
  - **Scatter**: dabs spread away from the stroke, several at once, random size, angle and roundness;
  - **Texture**: a pattern carves the stroke (chalk on grainy paper); scale, strength, invert;
  - **Dual brush**: a second shape cuts into the first;
  - **Colour**: hue, saturation, brightness varying at each dab, mix with white;
  - **Transfer**: flow (below 100%, dabs build up, like an airbrush), variations;
  - **Tablet**: with a stylus, pressure changes the size (and, if you wish, opacity or flow).
- With a graphics-tablet stylus, even the round brush follows pressure.

### Clone stamp (S)
Copies one part of the photo onto another: to remove a small defect by hand, duplicate a texture…
1. **Alt+click** on the area to copy (a cross marks it).
2. Paint where it should be copied: the cross follows, at the same distance.
3. The next strokes keep the same offset (like Photoshop's "Aligned" option). A new Alt+click chooses another
   area.

The stamp copies the photo **as you see it** (all visible layers) and paints on the chosen layer. Size, opacity
and hardness as for the brush.

### Patterns: paint bucket, Fill, Pattern stamp, Pattern overlay
The **87 shipped patterns** (paper, canvas, wood, stone…) and those you add to the library (Photoshop **.pat**,
GIMP, Krita, or a plain image) are used in four places. The pattern is **repeated** from the top left corner of the
image: two fills with the same pattern join seamlessly. **Scale**: 100 % = actual size (10 to 1000 %).
- **Paint bucket**: in the top bar, the list next to *All layers* switches from **Colour** to **Pattern**; the
  pattern thumbnail appears (click: choose another pattern) with its scale.
- **Edit > Fill with a Pattern…**: covers the chosen layer with a pattern (only inside the **selection** if there
  is one); pattern, scale and opacity of your choice. Ctrl+Z to go back.
- **Pattern stamp** (in the Clone stamp group: right-click its button): you **paint** with the pattern, at the
  brush size, opacity and hardness. No Alt+click needed.
- **Layer style > Pattern overlay**: the layer (a text for instance) takes the pattern, without touching its
  pixels; can be changed at any time.

### Remove (J, AI)
Paint over a small flaw (power line, stain, spot, dust): **on release**, it disappears (LaMa). As with *Erase*, the
result goes **directly into the chosen layer**. With the AI menu option "Put results in a new layer", it goes on a
"Removals" layer, reused for the following strokes. For a large object, use *Erase* (Shift+E), which offers several
results.

> **Tip**: use a **very good quality** image and work in **small areas**, one after another. The better the image
> quality, the more the removal respects the original image.

### One-click erase (AI)
In the same group as *Remove*. **Click the object** to remove (or draw a box around it): the AI (**SAM 3.1**) cuts
it out, the area is slightly enlarged (soft edge, hair), then **Erase** starts, with the shadow analysis and the
suggestions window. Ctrl+Z goes back step by step.

### Red eye
In the same group as *Remove*. **Click in the middle of the red eye** (or draw a box around it): the pupil reddened
by the flash turns dark again; the white highlight, the iris and the skin don't change. No AI, instant, in the
chosen layer.

### Healing brush (R)
Like the clone stamp, but the copy **takes on the surrounding light and colour**: ideal for a wrinkle, a skin
blemish, a scratch on a graded sky.
1. **Alt+click** a clean area.
2. Paint over the flaw: the raw copy shows while painting; **on release**, it is blended with its surroundings.

### Gradient (D)
Drag from the start to the end of the gradient (**Shift**: horizontal, vertical or 45°). Top bar: **Linear** or
**Radial**, then the **gradient preview**: click it to open the **gradient editor** (as in Photoshop). Inside the
selection if there is one. While you drag, the result shows **live** on the layer; it is applied when you release
the mouse (Ctrl+Z to go back).
- On a **text layer**, the gradient goes **on the letters only**, as a "Gradient overlay" style: the text stays
  editable, and a new gradient replaces the previous one. The direction and length of the drag give the angle and
  scale; to adjust them: **Layer > Layer style**.
- **Keep transparency** (box in the top bar): on an image layer, the gradient only goes on what is already painted
  (a cut-out object, a drawing); the empty space around stays empty.
- On a **mask** (mask thumbnail selected in the Layers panel; the top bar then shows **"→ in the mask"**), the
  gradient does not colour: it makes the layer more or less transparent, for a gradual fade (for example to blend
  two photos). Colours become greys there, and the transparent part of the gradient becomes the grey opposite to
  the paint colour (white for a dark colour). To colour, click the layer thumbnail first.
- The editor sets the **next** gradient: open it before dragging. In the Layer style window, on the other hand,
  each change in the editor shows on the layer straight away (Cancel brings back the previous one).

**Gradient editor**:
- At the top, the **ready-made gradients** (paint colour to transparent, black to white, rainbow, gold, chrome,
  copper, fire, sky…) and the ones you saved: one click loads one.
- The **bar** shows the gradient (the checkerboard = transparent). **Below the bar**, the **colour** stops; **above**,
  the **opacity** stops (black = opaque, white = transparent).
- **Add a colour**: click below the bar where you want it; the new stop takes the colour found there.
  **Double-click** the stop (or click the "Colour" box) to choose its colour. The **Paint colour** box makes the stop
  follow the current paint colour (small "P" in the stop).
- **Add an opacity stop**: click above the bar, then set its **Opacity** below.
- **Move** a stop: drag it, or type its **Location** in %. **Remove**: pull it away from the bar, press **Delete** or
  click **Delete** (there are always at least two stops of each kind).
- The small **diamonds** next to the selected stop set the **midpoint** of the transition between two stops: closer to
  a stop, the transition happens faster on its side.
- **Reverse** turns the gradient around. **Save to list…** keeps your gradient (with a name); **Remove from list**
  takes it away.
- The chosen gradient is kept from one session to the next.

### Paint bucket (K)
**What it is for**: filling a plain-coloured area in a single click, without painting it by hand. For example:
changing the colour of a plain background or a banner, filling the inside of a letter or a shape, colouring an area
of a line drawing, or filling a selection.

**How**: choose the colour (swatch in the top bar, or **Alt+click** on the photo to pick it), then click inside the
area: it fills until the colour changes.
- **All layers** (box in the top bar): where the bucket looks for the area to fill.
  - **Unticked** (default, as in Photoshop): in the **selected layer** only. On an empty layer, one click fills **the
    whole layer**, whatever is on the other layers.
  - **Ticked**: in the **visible image** (all layers together). Useful to colour a drawing whose lines are on
    another layer: the fill stops at the lines. Beware: it also stops at the edges of everything you see, even from
    another layer; if you then delete or move that layer, a "hole" appears in the fill.
- **Tolerance** (top bar): at 0, only the exact colour is filled; higher, the fill spreads to nearby shades (useful
  for a slightly graded background or a JPEG photo).
- If there is a **selection**, it stays inside it. It paints on the selected layer (tip: an empty layer above makes
  it easy to go back).

### Retouch brushes: Dodge, Burn, Sponge, Blur, Sharpen, Smudge, History
Two families in the toolbar (right-click or press and hold to choose), like Photoshop. They change the pixels of
the **chosen layer**, under the brush; **Strength** (top bar) says how much, size and hardness are set as for the
brush. Going over the same place during one stroke does not strengthen the effect; a new stroke does. Each stroke is
one Undo step.

| Tool | What it does |
|---|---|
| **Dodge** | Lightens. **Tones**: *Shadows*, *Midtones* or *Highlights* (only those tones move: lighten the shadows of a face without burning the forehead) |
| **Burn** | Darkens, with the same choice of tones (darken a sky, an edge) |
| **Sponge** | **Desaturate**: dulls the colours (down to grey); **Saturate**: boosts them |
| **Blur** | Blurs (a background, skin texture, a flaw). On a **mask**, softens its edge |
| **Sharpen** | Makes details sharper (eyes, letters); at low strength, or grain appears |
| **Smudge** | Spreads the colour along the stroke, like wet paint; the strength says how far it spreads |
| **History brush** | Paints back the **snapshot**: at first, the photo as it was opened. To undo an effect in some places only. **Take a snapshot** (top bar) keeps the current state. It is under the Clone stamp, and also at the bottom of the **History** panel (*History brush* button) |

### Eyedropper, pencil, mixer brush, symmetry
- **Eyedropper** (I): click (or drag) on the photo, the colour becomes the brush colour. Top bar: **Sample** (1 pixel,
  or the average of a 3 to 31 pixel square, useful on a grainy photo) and **Selected layer only** (otherwise: the
  image as you see it). With the brush, Alt+click does the same.
- **Pencil** (N, grouped with the colour brush): **crisp** stroke, pixel by pixel, no soft edge; for pixel art or
  pixel-precise retouching (size 1 to a few pixels).
- **Mixer brush** (grouped with the colour brush): the brush comes loaded with its colour, which **blends** with the
  canvas colour and runs out little by little, like real paint. **Mix** (top bar): share of the canvas picked up at
  each dab (0%: mostly the brush colour, 100%: mostly the canvas colour).
- **Symmetry** (small mirror button in the top bar, with the brush, pencil, mixer and retouch brushes): each stroke is
  also painted mirrored, **left ↔ right**, **top ↔ bottom** or **both** (4 strokes), around the middle of the image.
  For a logo, a mandala, a face.

### Patch and Move an object (AI)
- **Patch** (grouped with the Healing brush): circle the flaw (or keep your selection), then drag it onto a **clean
  part** of the photo: it replaces it, matched to the surrounding light and colours (like Photoshop's Patch tool).
  A single Undo step.
- **Move an object (AI)** (grouped with Move): select the object (object selection, lasso…), then drag it to its new
  place. The AI **rebuilds the background** at its original place (several proposals, like Erase), then the object
  is placed at its new position, in a **new layer** (you can still adjust it with Move).

### Liquify (Filters > Liquify…, Ctrl+Shift+X)
To shape the image with a brush, like Photoshop's Liquify: slim a silhouette, stretch a letter, bloat a detail. A
window opens with the chosen layer; you paint on it with one of the tools:

| Tool | What it does |
|---|---|
| **Push** | The image follows the stroke (move an outline, stretch) |
| **Bloat** | Enlarges what is under the brush; keep the button pressed or go over again to strengthen |
| **Pucker** | Shrinks what is under the brush |
| **Twirl** | Turns what is under the brush |
| **Reconstruct** | Gradually goes back to the original image where you paint |

**Size** (in photo pixels) and **Pressure** are set on the left. **Undo the last stroke** and **Reconstruct all** let
you go back before applying. The preview is reduced to stay fast, but the result is computed at full resolution at the
end, without blur. With a selection, only the selected area changes. The whole Liquify is one Undo step.

### Shapes (U)
Drag to draw a **rectangle**, **rounded rectangle**, **ellipse**, **star**, **polygon**, **line** or **arrow**
(**Shift**: square, circle, straight line). **Sides**: number of points of the star or sides of the polygon; **Depth**: depth of the star's points (small = thin
points); **Roundness**: corner radius of the rounded rectangle (0% = sharp corners). Top bar:
**Fill** and **Outline** (boxes, each with its colour: click the colour to change it) and the outline **thickness**.

- **Point by point**: one click per point; click the first point (or press **Enter**) to close; **Esc** cancels.
- **Freehand**: draw the outline as with the lasso; the shape closes when you release.

Each shape goes on a **shape layer** ("editable shape" in Layers), as in Photoshop: choose that layer with the Shapes
tool or the Pen, and the top bar shows its settings; changing them redraws the shape (one Undo step). Moved, resized,
rotated (Ctrl+T), or the image enlarged: the shape is redrawn sharp and stays editable; it is kept in the .piximg
file.

**Editing a finished shape** (Shapes tool or Pen, with its layer selected):
- **Sides, Depth, Roundness**: change them in the top bar, the shape is redrawn in the same place (even after being
  moved or rotated). This works for shapes drawn by dragging, as long as their points have not been moved by hand
  (they then become free shapes).
- **Drag a point** to move it, or a **handle** to change the curve.
- **Click the outline**: **one more point** there (the shape does not move), which you can drag right away.
- **Ctrl+click a point**, or **Delete** after touching it: the point is **removed** (at least 3 must remain, or 2 for
  a line).
- **Alt+click a point**: a **corner** becomes a smooth **curve**, and the other way round.
Each change is one Undo step. The eraser, a filter or the AI turn it into an ordinary image (a message says so; Ctrl+Z to go back); Layer >
right-click > **Convert to image** too.

### Pen (A)
To draw free shapes, with straight lines and curves, point by point (like Photoshop's Pen):
- **click**: a corner point; **click and drag**: a curve point (you pull its handles); **Shift**: at 45°;
- **click the first point**: the path closes; **Enter** or **double-click**: it stays open (a stroke);
- **Backspace** removes the last point, **Esc** drops the path.

**Mode** (top bar): **Shape** (the path becomes a shape layer, with the fill and stroke of the bar) or **Selection**
(the closed path becomes the selection; Shift when finishing: added, Alt: removed).

With a shape layer chosen, the Pen shows its points: drag a **point** to move it, or a **handle** to change the curve
(the other handle follows; **Alt**: the handle moves alone and makes a corner). Clicking the outline, Ctrl+click,
Delete and Alt+click on a point: as with the Shapes tool (see above).

A **text** retouched with the brush or the stamp becomes an image (a message reminds you; Ctrl+Z to go back).
Groups and adjustment layers have no pixels: a message asks you to choose an image layer or a mask.

### Create: collage, panorama, GIF, ID photo, vectorize…
- **File > New photo collage…**: add your photos (drag the thumbnails to change the order), the number of columns,
  the size, the spacing between photos, rounded corners and the background colour. Each photo fills its cell and
  arrives **in its own layer** (to move or transform afterwards).
- **File > Stitch a panorama…**: choose photos taken from the same spot while turning, overlapping by about a third.
  Pixane joins them and cuts the empty edges; the panorama opens as a new image.
- **File > Export an animated GIF…**: each checked layer becomes a frame of the animation (from the bottom up), with
  the duration of each frame, the width, *Loop* and *Back and forth*.
- **Image > ID photo…**: choose the format (35 × 45 mm for Belgium and France, 2 × 2 inches for the United States…),
  then **click on the top of the head** (hair included) **and on the chin**: the red frame follows the format's
  rules (head size, margin above). *Find the head (AI)* places both points for you (SAM 3.1, a few seconds); drag a
  point to correct it. Result: one photo, or a **10 × 15 cm (4 × 6 in) sheet** filled with copies and cut
  lines, at 300 dpi: print it at 100%, without "fit to page".
- **Image > Vectorize…**: the layer (a logo, a drawing, a scanned text) becomes vector shapes, in colour or black and
  white, more or less detailed, with a preview. OK puts it in a new layer; *Save the SVG…* keeps the vector file (it
  can be enlarged without blur, for cutting or printing).
- **Layer > Recover a lettering…**: select a title or a logo of the image (keeping a little background around it): its
  letters become a **vector layer**, at the same place, sharp at any size (Ctrl+T), which can be recoloured or given a
  layer style. No AI: the outline is the one of the image, nothing is invented. Settings, with a preview: colour of the
  letters (found automatically), accepted shades (worn or graded letters), thickness, smoothing (very compressed image),
  specks to remove. Best for letters of one colour; an outline or a shadow of another colour is recovered separately,
  by choosing its colour. The image below does not change: to remove the old title, use *Erase*.
- **Edit > Paste in perspective…** (vanishing point): copy an image (Ctrl+C), then drag its 4 corners onto a surface
  seen at an angle (wall, screen, poster, façade); Enter: the image is placed there following the perspective, in a
  new layer.
- **Layer > Double exposure…**: a second photo (open or a file) appears **inside the subject's silhouette**: the
  selection (Select > Select subject, for example) or, without a selection, the dark areas of a silhouette on a light
  background. New layer in Screen mode, with a mask: paint the mask or change the mode and opacity to adjust.
- **"3D text" and "Golden 3D text" styles** (Layer style): a raised thickness behind the letters.
- **Snapshots** (History panel): *New snapshot…* keeps the state of the image under a name ("Before colours"…); a
  double-click goes back to it (Ctrl+Z undoes that). They last while the image is open.
- **AI > Face retouch (AI)…**: check *Natural smile*, *Eyes wide open*, *Looking at the camera*, *Smoother skin*,
  *No dark circles*, *Younger*, *Older*, *Whiter teeth*. **AI > Make-up (AI)…**: *Natural make-up*, *Lipstick*,
  *Eyeshadow* (with a colour), *Eyeliner and mascara*, *Blush*, *Evening make-up*. The person, the pose, the
  background and the **skin tone** stay the same (only the make-up colours are added; a black and white photo stays
  black and white); with a selection, only that area changes. Same engine as *Edit with an instruction*
  (Flux Kontext, about 1 minute per option).

### Faces, background, clothes, framing, document, puppet
- **AI > Restore blurry faces (AI)…**: the AI finds each face, straightens it and makes it sharp again with
  **GFPGAN** (old photo, blurry or too small photo), then puts it back with blended edges. *Strength* slider: 100% =
  the redone face, less = blended with the photo (more natural; GFPGAN may slightly change the eye colour). Only
  faces **seen from the front** (both eyes visible) are redone: a profile is left as it is (GFPGAN invented a beard
  and eyes there). A face the AI cannot redo faithfully (too small, too blurry, or a blurred patch taken for a face)
  is also left as it is: it would have invented eyes and a mouth there. GFPGAN v1.4 model (349 MB, Apache-2.0), *Restore blurry faces* box when installing the AI engine.
- **AI > Face liquify (AI)…**: *Bigger eyes*, *Slimmer face*, *Slimmer nose*, *Smile*, *Wider mouth* sliders (left of
  the middle: the opposite), with a live preview, for all faces in the photo.
- **AI > Change clothes (AI)…**: T-shirt, shirt, suit and tie, leather jacket, sweater, evening dress, sportswear or
  only the colour, with a colour of your choice; the person, the pose and the background stay. Flux Kontext, about
  1 minute per option.
- **AI > New background (AI)…**: the subject stays, the background is redone by the AI from a choice (white, grey or
  black studio, beach, city at night, forest, blurred office, sunset, mountains, concert stage, neon, bricks) or
  your description; several options as with *Fill*. Or *Another photo*: it becomes the background, and the subject
  goes into its own layer with a mask (*Layer > Harmonize with the background* matches its colours).
  A title placed on the photo (cover) goes away with the old background: it is not taken for the subject (no more
  fake words).
- **Image > Suggested crop (AI)…**: the AI finds the subject and suggests framings (rule of thirds, centred subject,
  square, portrait 4:5, landscape 16:9) as thumbnails; double-click to crop, Ctrl+Z to go back.
- **Image > Clean a photographed document…**: a sheet, a receipt, a page photographed at an angle is found,
  straightened (seen from the front), and its background turns plain white (shadows removed); in colour, grey or
  black and white. The result opens as a new image.
- **Edit > Puppet warp…**: place pins with a click on the layer (on what must stay in place and on what must move),
  then drag one to bend the subject (an arm, a leg, a text); right-click: remove a pin. Works best on a cut-out
  subject, in its own layer.

---

## 9. Image adjustments

**Image > Image adjustments…** menu (Ctrl+U): correct light, colours and sharpness.

| Setting | From … to | Effect |
|---|---|---|
| **Brightness** | -100 to +100 | Lightens or darkens, keeping black and white |
| **Contrast** | -100 to +100 | Spreads or brings together lights and darks |
| **Saturation** | -100 to +100 | More vivid or duller colours; -100 = black and white |
| **Hue** | -180° to +180° | Rotates all colours (red becomes orange, green…) |
| **Temperature** | -100 to +100 | Warmer (orange) or cooler (blue) |
| **Sharpness** | 0 to 200% | Enhances details |

- The adjustment applies to the **layer chosen** in the Layers panel; if there is a **selection**, only inside it
  (with its soft edges). The window reminds you at the top.
- **Preview on the photo**: you see the result live while moving the sliders (on a large photo it arrives after a
  fraction of a second). Untick to compare with the original.
- **Reset** sets everything back to zero, **Apply** keeps the result, **Cancel** (or Esc) leaves the photo as it
  was. After Apply, Ctrl+Z undoes the adjustment.
- **Auto**: suggests a brightness, contrast and temperature (from the photo, or the selection); the sliders can
  still be adjusted afterwards.
- A **locked** layer is protected; an adjusted **text** becomes an image.

### Levels, Curves, Colour balance, Black & white, Vibrance… (Image > Adjustments menu)
As in Photoshop, with live preview and histogram. They change the pixels of the **selected layer** (inside the
selection if there is one). To be able to come back to them later, use an **adjustment layer** instead (chapter 6).

| Adjustment | Shortcut | What it does |
|---|---|---|
| **Levels** | Ctrl+L | Input black, grey (gamma) and white points, output black and white; per channel (RGB, red, green, blue). **Auto** sets black and white from the photo |
| **Curves** | Ctrl+M | Tone curve: click to add a point, drag to move it, right-click to remove it; per channel. An S curve adds contrast |
| **Colour balance** | Ctrl+B | Pushes **Shadows**, **Midtones** or **Highlights** towards Cyan–Red, Magenta–Green, Yellow–Blue; *Preserve luminosity* |
| **Black & white** | Ctrl+Alt+Shift+B | Converts to black & white choosing the lightness of each colour (reds, yellows, greens, cyans, blues, magentas); **Tint**: colours the greys (sepia…) |
| **Vibrance** | — | Mostly boosts dull colours, sparing those already vivid (skin); **Saturation**: all colours equally |
| **Replace colour** | — | Click the colour to change in the preview (Shift+click: add one, Alt+click: remove one), set the **Tolerance**, then the **Hue**, **Saturation** and **Lightness**: only those pixels change, folds and shadows kept (a red jumper turns blue) |
| **Colours from another image** | — | Your photo takes on the **colour mood** of a reference image: another open photo (list) or a file (**File…**). **Strength** and **Light from the reference** (0 %: only the colours change; 100 %: the light too) |
| **Photo filter** | — | Like a colour filter in front of the lens: warming, cooling, sepia… or a custom colour; **Density**; *Preserve luminosity* |
| **Channel mixer** | — | Each output channel (red, green, blue) is made of a share of red, green, blue and a constant; **Monochrome**: custom black & white |
| **Gradient map** | — | Dark tones take the colour on the left of a gradient, light tones the one on the right ("duotone", poster effects); *Invert* |
| **Invert** | Ctrl+I | Inverts the colours |
| **Threshold** | — | Black or white depending on lightness (stamp, stencil effect) |
| **Posterize** | — | Keeps few shades per colour: flat areas like a poster |

All of them also exist as an **adjustment layer** (Layer > New adjustment layer), editable at any time.

### Filters (Filters menu)
**Gaussian blur**, **Motion blur** (angle, distance), **Radial blur** (*Rotation*: pixels spin around the centre;
*Zoom*: they streak towards the centre; amount, centre in %), **Lens blur** (like a real lens: each point becomes a
small disc; very bright points become **round highlights**: set their strength and threshold), **Surface blur**
(smooths skin or a sky while keeping edges sharp; *Threshold*: from which colour difference an edge is kept),
**Noise reduction** (strength, keep details, colour noise),
**Sharpen** (amount, radius, threshold: Photoshop's unsharp mask), **Vignette** (darken or lighten the edges:
strength, centre size, softness, round), **Lens correction** (*Distortion*: straightens lines curved like a
barrel or a pincushion, the image is enlarged just enough to leave no empty corner; *Vignetting*: brightens dark
corners; *Colour fringes*: removes red or cyan edges; set by hand, no camera profile), **Add grain** (*Amount*;
*Grain size*: from 1, fine sensor grain, to 10, coarse film grain; *Colour grain*: 0 % = grey grain, 100 % = coloured
grain; *Less in highlights and shadows*: like on a real photo, whites and blacks stay clean; also handy to give an area
retouched or redone by the AI the same grain as the rest), **Soften layer edges** (*Width* in pixels: the outline of
what is visible in the layer, for example a cut-out person or a pasted object, becomes gradual; it softens inwards,
so the object does not grow and gets no halo; with a selection, only the edge inside it is softened. To soften the
edge of a *selection* before a task: Select > Modify selection > Soften edges). Same behaviour as
adjustments: live preview, selected layer, inside the
selection if there is one, one step in Undo. They also work on a mask.

**Creative effects** (at the bottom of the Filters menu, same behaviour):
- **Retro**: **Halftone (pop art)** (printing dots, black and white or four CMYK inks; dot size, angle), **VHS tape**
  (shifted colours, scan lines, noise), **Old film** (colours faded towards sepia, grain, scratches and dust),
  **Pixel art** (pixel size, number of colours).
- **Painting**: **Watercolour** (soft flat areas, paper grain), **Oil painting** (brush stroke size, relief),
  **Pencil sketch** (graphite or coloured pencils), **Comic book** (a few tones and black outlines),
  **Spray or charcoal edge** (on a transparent layer: text, logo, shape: the outline becomes irregular, with droplets
  around it; edge width, amount and distance of the droplets; *Variant* changes the randomness. A text or an SVG then
  becomes an image: duplicate the layer first to keep an editable original).
- **Light**: **Lens flare** (source position in %, size, strength), **Sun rays** (bright areas are stretched from the
  source; threshold, length), **Light leaks** (colour patches coming from an edge; colour, side, variant).
- **Miniature effect**: a sharp band (adjustable height and width), the rest blurred and the colours more vivid: the
  scene looks like a scale model.
- **Border and frame**: Polaroid, simple frame, rounded corners (transparent), torn edges, mat, film strip;
  thickness and colour (white, black, cream). The image size does not change.

### Actions (ACTIONS panel)
As in Photoshop: **record** a series of operations, then **replay** it in one click on other photos.
- **● Record**: give a name, then do your work: **adjustments** (Image > Adjustments), **filters**, **image size**
  (kept as a percentage when the proportions do not change: it works on photos of any size), **rotations** and
  **flips** are added to the action. **■ Stop** ends it.
- Also recorded: the **selection** (*Select all*, *Deselect*, *Inverse*), **layers** (*New*, *Duplicate*, *Merge
  down*, *Flatten*) and **AI tools**: *Select subject*, *Remove background*, *Upscale* of the whole image and
  *Reduce noise*. Example: Select subject, then a blur after Inverse selection = a blurred background on every photo.
  AI tools take the first proposal and need the AI engine ready (a window shows the progress, Cancel stops it without
  changing anything). **Brush strokes** are not recorded: they depend on each photo.
- **▶ Play** (or double-click): the action replays on the open photo, with no window, with the same settings;
  **a single step** in Undo.
- **…**: *Rename*, *Delete the action or step*, *Export* / *Import* actions (.json, to keep or share them).
- **File > Batch processing**: choose an action to play it on **a whole folder**.

---

## 10. Image menu: size, rotation, transform

- **Mode**: **RGB colour** or **Greyscale**. In greyscale the image is shown and saved in grey (JPEG, PNG, TIFF in
  true grey); the layers keep their colours, so you can go back to RGB without losing anything.
- **8, 16 or 32 bits per channel** (*Image > Mode*, like Photoshop): in 8 bits each colour has 256 shades; in
  **16 bits**, 65,536; in **32 bits (HDR)**, floating-point numbers (see below). Useful for strong edits (levels, curves, brightening a dark photo), **gradients** and skies: no **banding**
  (visible steps) even after several adjustments. The window title shows **(16 bits)**. Ctrl+Z undoes the change.
  - **Opened in 16 bits automatically**: 16-bit PNG, TIFF and PSD files, and **RAW photos** (developed in 16 bits).
  - **Saved in 16 bits**: .piximg, PSD, TIFF, PNG. JPEG, WebP and BMP only have 8 bits: the image is saved in 8 bits
    there, with **dithering** (see below).
  - **Computed in 16 bits**: layer blending (blend modes, adjustment layers, masks), all **adjustments** (Image
    adjustments, Levels, Curves, Balance…), **filters** (blurs, sharpen, noise, vignette), the **Gradient** tool and
    fill layers, image size, rotate, flip, straighten, transform, crop, Expand.
  - **Brushes work in the image's depth**: brush, eraser, clone stamp, history brush, Dodge / Burn, Sponge, Blur,
    Sharpen and Smudge (in 16 bits, without rounding to 256 shades).
  - The other tools (paint bucket, text, AI…) work in 8 bits, **only where they change the image**: the rest of the
    layer keeps its 16 bits. The AI always returns an 8-bit result, placed only in the area it worked on.
    *Content-aware scale* brings the whole layer back to 8-bit precision.
  - A 16-bit image takes **twice as much memory**, and filters are a little slower.
- **32 bits per channel (HDR)** (*Image > Mode > 32 bits per channel (HDR)*): for **HDR** photos (merged exposures,
  3D renders). A colour can be **brighter than white**: the sun, a lamp or a very bright sky keep their detail, and
  the exposure can be lowered afterwards without losing anything. The window title shows **(32 bits)**.
  - **Opened in 32 bits automatically**: **.exr** (OpenEXR), **.hdr** (Radiance) and **32-bit TIFF** files.
  - **Saved in 32 bits**: .piximg, EXR, HDR, TIFF. PSD and PNG are saved in 16 bits, JPEG in 8 bits: whatever is
    brighter than white becomes white there (first switch to 16 or 8 bits with *HDR toning* to choose how to bring
    it back).
  - **Computed in 32 bits**, without clipping to white: layer blending, adjustment layers, adjustments, filters,
    Gradient, fill layers, size, geometry, and brushes (the **clone stamp** also copies the areas brighter than
    white). An adjustment treats a too-bright colour while keeping its brightness.
  - **View > 32-bit exposure…**: makes the on-screen preview brighter or darker (in stops) to look at the areas
    brighter than white. The image and its exports do not change.
  - **HDR toning**: when switching a 32-bit image to 16 or 8 bits, a window opens if the image has colours brighter
    than white: **Exposure** (lower it to recover the sky), **Gamma** (midtones), and **Compress the highlights**
    (everything is brought smoothly under white, nothing is clipped). A preview shows the result.
  - A 32-bit image takes **four times as much memory** as in 8 bits.
- **Dither to 8 bits** (*Image > Mode*, checked by default): when a 16 or 32-bit image is shown on screen, exported to JPEG /
  WebP, or brought back to 8 bits, a very light invisible grain is added so gradients show no steps (like Photoshop's
  "dither"). Uncheck it for a grain-free conversion to 8 bits.
- **Canvas size…** (Ctrl+Alt+C): enlarges the sheet **without stretching the image** (for example to add a bleed
  or a band for a title), or crops it.
  - New **width** and **height** in pixels, inches, cm, mm, points, picas or **percent**; **Relative**: you type
    what you add (e.g. +200 px).
  - **Anchor**: where the image stays (centre, top left…); the arrows show where the sheet grows.
  - **Preview**: the new sheet, the added colour and the image in its place; what will be cropped is shown faded,
    with a red dashed outline.
  - **Added colour** on the bottom layer: white, transparent, black or a colour of your choice.
  - Texts stay editable, guides follow; Ctrl+Z undoes it. What extended beyond the canvas reappears if it falls
    inside the new canvas.
- **Reveal all**: the canvas grows to show all the pixels that extend beyond the layers.
- **Image size…** (Ctrl+Alt+I): in pixels or %, proportions kept (tick box), quick buttons (for example 1920 px
  for screen and Internet). No AI: to enlarge with more detail, prefer Upscale. **Preview**: the centre of the
  image at 100%, before (left) and after (right), to judge sharpness.
- **Content-aware scale…**: change the **proportions** (a square to 16:9, a landscape to 4:5…) **without squashing
  the subject**: mostly the areas without detail (sky, wall, plain background) are stretched or compressed.
  - **Width**, **Height**, or a quick **format** (1:1, 4:3, 3:2, 16:9, 3:4, 4:5, 9:16: the longest side is kept).
  - **Protect the selection**: first select the subject (Select > Select subject): it is not distorted at all.
  - **Content protection**: 0% = ordinary stretch, 100% = only areas without detail change.
  - **Preview** of the result. All layers follow, masks and selection too; texts, shapes and brush strokes become
    images (Ctrl+Z to undo).
- **Rotate** 90° right, left or 180°, **Flip** horizontally or vertically: the whole image, all layers, lossless.
  Flipped texts become images; rotated ones stay editable.
- **Rotate by an angle…**: the whole image rotates by the typed angle, **to the degree** (or tenth of a degree),
  from -359.9° to +359.9° (positive: clockwise). The canvas grows to keep everything; the corners are transparent.
- **Straighten…**: rotate by a small angle (-45° to +45°) with a grid to align the horizon or a wall.
  *Crop to remove the empty corners* (ticked by default); unticked, the image grows and the corners are
  transparent.
- **Perspective crop**: for a **facade, a painting, a document, a screen photographed at an angle**. Drag the
  **4 corners** onto the edges of the object (a perspective grid helps follow its lines; inside: move everything),
  then **Enter**, double-click or **Crop**: the object becomes a **straight rectangle** filling the image (width and
  height of its longest edges). Texts become images. Esc: cancel; Ctrl+Z while adjusting puts the previous corner
  back.
- **Edit > Transform layer** (Ctrl+T): a frame surrounds the **chosen layer**. To enlarge, shrink or rotate **a
  single element** of the layer, **select it first** (rectangle, lasso, magic wand…): the frame surrounds only that
  element, the rest of the layer does not move, and its original place becomes transparent.
  - **corner**: size, proportions kept (Shift: free); **side**: width or height only;
  - **inside**: move; **outside** (the cursor becomes a round arrow): rotate, **degree by degree** (Shift: by 15°);
  - the top bar shows **Width**, **Height** (in %) and **Angle** (in degrees) in boxes where you can **type the
    exact value** (arrows: 1°; Shift+arrows: 10°); **Enter**, double-click or **Apply** to keep, **Esc** or
    **Cancel** to go back. Changing tool also applies.
  - **Mode** (top bar, or **Edit > Transform**):
    - **Free**: as above. **Ctrl+corner**: that corner moves on its own (switches to *Distort*).
    - **Perspective**: a dragged corner moves the neighbouring corner **as a mirror** (dragged down, the edge
      shrinks; dragged sideways, it widens): like a facade seen at an angle.
    - **Distort**: each corner moves on its own, to **put an image on a screen, a box, a wall, a 3D sleeve**; an
      edge middle moves that whole edge.
    - **Warp**: a **grid of 16 points** (circles for handles, squares at the corners): drag them to bend, inflate,
      fold the image (flag, mug, waving page). A corner takes its two handles along.
    - In these three modes, **inside** = move, **outside** = rotate the whole shape; Ctrl+Z undoes the last move.
      The Width / Height / Angle boxes are greyed out.
  A transformed text becomes an image (to keep a text editable, use the Text tool).

Everything can be undone with Ctrl+Z.

---

## 11. Tips

Advice for better results. This chapter also opens from **Help > Tips**.

### Artificial intelligence
- **AI is not magic**: a good result comes from one small edit after another. Work in small areas, keep the best
  option, then start again from it.
- **Remove tool (AI)**: use a **very good quality** image and work in **small areas**, one after another. The
  better the image quality, the more the removal respects the original image.
- **Erase**: paint **a little wider** than the object, shadow included. The analysis before erasing offers to add
  it when it finds it.
- **Large object**: use *Erase* (Shift+E), which offers several results; *Remove* (J) is meant for small flaws
  (wire, stain, dust).
- **Disappointing result**: run it again, or pick another suggestion in the results window; the AI never gives the
  same thing twice.
- **The AI is bad at writing text**: add text afterwards with the Text tool.

### Selection
- **Magic wand**: after clicking, drag the mouse right or left to adjust the tolerance live.
- **Polygonal lasso** (Lasso bar): handy for objects with straight edges (window, sign, screen).
- **Shift** adds to the selection, **Alt** removes from it, while drawing.

### Text
- **Double-click** a text on the photo or its layer: it opens for editing.
- **Dragging over the letters** on the photo chooses them; **Ctrl + drag** (or the frame's edge) moves the text.
- **Find a similar font**: draw tightly around the text on the photo; tick *Free Google Fonts* to also search among
  nearly 2,000 free fonts.

### Layers and retouching
- **Paint or retouch without damaging the photo**: add an empty layer above and work on it; you can erase or delete
  it at any time.
- **Move several layers together**: group them (Ctrl+G), choose the group, then the Move tool (V).
- **Drop shadow** (layer style): drag the round point on the photo to place the end of the shadow.
- **Fine work** (gradients, strong adjustments): switch the image to **16 bits** (Image > Mode) or create it in
  16 bits directly.

## 12. Shortcuts

| Key | Action |
|---|---|
| H, V, M, L, B, E, G, T | Hand, Move, Rectangle, Lasso, Brush, Selection eraser, Layer eraser, Text |
| C, P, S | Crop, Colour brush, Clone stamp |
| J, R, D, K, U | Remove (AI), Healing brush, Gradient, Paint bucket, Shapes |
| Alt+click | (Colour brush, Paint bucket) pick a colour; (Clone stamp, Healing brush) area to copy |
| `[` / `]` | Smaller / larger brush |
| Space (held) | Move the view |
| Shift / Alt (when starting a rectangle or a lasso) | Add / Remove |
| Alt (held, selection brush) | Remove for one stroke |
| Shift+E, Shift+R, Shift+A, Shift+U | Erase, Fill, Expand, Upscale |
| Shift+F | Recover the background |
| Ctrl+Z, Ctrl+Y | Undo, Redo |
| Ctrl+A, Ctrl+D, Ctrl+Shift+I | Select all, Deselect, Invert |
| Ctrl+X, Ctrl+C, Ctrl+V, Del | Cut, Copy, Paste (new layer), Delete selection |
| Ctrl+U | Image adjustments |
| Ctrl+L, Ctrl+M, Ctrl+B, Ctrl+Alt+Shift+B | Levels, Curves, Colour balance, Black & white |
| Ctrl+I | Invert |
| Ctrl+G, Ctrl+Shift+G | Group, Ungroup |
| Ctrl+Alt+G | Clipping mask (the layer only shows inside the one below) |
| Ctrl+H | Find and replace in texts |
| Ctrl+\ | Paint the layer's mask / pixels |
| Ctrl+Alt+R | Refine edge |
| Ctrl+R, Ctrl+', Ctrl+;, Ctrl+Shift+; | Rulers, Grid, Guides, Snap |
| Ctrl+W, Ctrl+Tab, Ctrl+Shift+Tab | Close photo, Next photo, Previous photo (among the open photos) |
| Ctrl+Alt+Page Down, Ctrl+Alt+Page Up | Next photo, previous photo **in the folder** |
| Ctrl+F | Search a command |
| Ctrl+Alt+K | Change the keyboard shortcuts |
| Shift+H | Rotate view |
| Ctrl+Shift+X | Liquify |
| Ctrl+Alt+Shift+S, Ctrl+Alt+Shift+W | Export for web, Export as |
| Ctrl+P | Print |
| Arrows (Shift: x10) | Move the selection (selection tools) |
| Ctrl+N, Ctrl+Alt+V | New image, New image from clipboard |
| Ctrl+Alt+I, Ctrl+Alt+C | Image size, Canvas size |
| Ctrl+Alt+Y | Print preview (CMYK) |
| Ctrl+Alt+B | Compare before / after |
| Ctrl+T | Transform layer (Enter apply, Esc cancel) |
| Ctrl+Alt+F | Layer style |
| Ctrl+Shift+N, Ctrl+J | New layer, Duplicate layer |
| Ctrl+Alt+S, Shift+B | Select subject, Remove background (AI) |
| O, Q, W, Y | Object selection (AI), Quick selection (AI), Magic wand, Text selection |
| Drag after a magic wand click | Adjust the tolerance live |
| Right-click on a tool with a small triangle | Choose another tool of the group |
| Ctrl+0, Ctrl+1 | Fit, 100% |
| Enter / Esc | (Expand) Start / Cancel; (Crop) Apply / Cancel |
| Shift (while rotating a text) | Rotate in 15° steps |
| Ctrl+O, Ctrl+S, Ctrl+Shift+S | Open, Save, Save as |
| Ctrl+E | Merge layers |
| Shift+M | Edit with an instruction (AI) |
| Shift+Q | Quick mask |
| Ctrl++, Ctrl+- | Zoom in, Zoom out |
| Ctrl+Alt+←, Ctrl+Alt+→ | Rotate view left, right (15°) |
| Ctrl+, | Preferences |
| Ctrl+Q | Quit |
| F1 | Guide, opened at the shortcuts (Help > Pixane Photo guide: the whole guide, with a search) |

---

## 13. Hardware and licences

**Installation**: run `Pixane-Photo-Setup-<version>-64bits.exe`.
1. Installation language (it will also be Pixane Photo's language, which can be changed later in View > Language).
2. Just for me (default, no administrator rights) or for all users.
3. Installation folder: by default `…\Pixane\Pixane Photo` (the `Pixane` folder gathers the programs of the
   Pixane Suite). An older installation (`…\Pixane`) is moved there automatically: settings, projects, AI engine
   and shortcuts are kept.
4. **PC check**: NVIDIA graphics card and its memory (8 GB recommended), free space, AI engine (ComfyUI) found or
   not. If ComfyUI is installed elsewhere, use **Browse…** to select its folder.
   Without ComfyUI, Pixane Photo opens, edits (layers, text) and saves photos, but the AI actions do not work.
5. **AI engine** (only if ComfyUI is not found): list of what will be downloaded, with size, site and licence
   (21.5 GB to download, about 31 GB on disk); engine folder (default `%LOCALAPPDATA%\Pixane\moteur`); optional
   **Flux Schnell** box for "Sharp upscale" (11.8 GB more); the **I accept the FLUX.1 [dev] licence** box
   (non-commercial use) is required to install the engine. You can also untick it: Pixane Photo installs without the
   engine.
6. Options: desktop icon; open .piximg files with Pixane Photo; **interface size** (normal, compact 85 %, large
   125 %, very large 150 %; does not replace a choice already made in Pixane Photo).
7. At the end, the **Install the AI engine** window downloads and installs everything (ComfyUI portable, its
   extensions, the models). It shows progress, speed and time left. You can **Stop** at any time: the download
   resumes later where it stopped (even after a connection loss). Each file is checked (SHA-256 checksum).

The same window opens from **AI > Install the AI engine…** (for example to add Flux Schnell later, or **Flux
Kontext** — 11.9 GB, optional — for *Restore an old photo*), and Pixane Photo
offers it at start-up if it finds no engine. If a ComfyUI installed another way is already there (ComfyUI Desktop, portable
ComfyUI…), Pixane Photo uses it as it is: at start-up it asks ComfyUI what it already has and, if extensions or models are
missing, offers the **Complete the AI engine** window (also from **AI > Install the AI engine…**). It lists **only
what is missing** (size, licence, source, folder) and puts it into that ComfyUI's folders, even a shared models
folder, without replacing or deleting anything. Flux Schnell and Flux Kontext can be added as options. If new
extensions are added to an open ComfyUI Desktop, close it and open it again so that it loads them. A ComfyUI too
old for a feature (for example object selection) is reported: Pixane Photo does not update it itself.

**AI engine updates**: the versions of ComfyUI, the extensions and the models are chosen and tested with each
version of Pixane Photo; nothing changes on its own. When a new version of Pixane Photo needs other versions, Pixane Photo offers
it once at start-up (list and download size), and the **Install the AI engine** window shows the state of each
item (*up to date*, *new version*) with the **Update** button. Only what changed is downloaded. ComfyUI is replaced
while keeping its models, extensions and settings; a replaced old model is deleted. The engine is stopped during the
update and restarted afterwards. A ComfyUI installed another way (for example ComfyUI Desktop) updates itself:
Pixane Photo does not touch it.

**Help > Check for updates…** (or at startup, if *Check for updates at startup* is ticked): when a new version exists, a window shows **what's new** (new features, fixes) in every version you do not have yet; **Download and install** does everything: Pixane Photo downloads the new version, checks that it carries the **author's signature** of the Pixane Suite and that the file is complete and intact (otherwise nothing is installed), asks you to save modified images, closes, installs without questions **in the same folder** (settings kept) and opens again. **View on GitHub** opens the version's page, to install by hand. After an update, if the new version brings **options that need a download** (an AI model, fonts…), the **New options available** window shows them once (what they do, size, licence): tick the ones you want, or *Not now* (they stay in Preferences and AI > Install the AI engine). A new version also installs over the old one with the installer (settings kept). To uninstall: Windows Settings > Apps. The uninstaller
asks two questions (default answer "No"):
- also delete the **AI engine installed by Pixane Photo** (ComfyUI, extensions, models)? A ComfyUI installed another
  way, such as ComfyUI Desktop, is never touched;
- also delete the **settings** (language, theme, last folder, text style, engine folder) and the logs?

**Licences and test hardware**:
- Pixane Photo: Pixane Licence 1.3, © 2026 Georges Christophe (chrypox): free of charge, may be modified and shared,
  author's name required, no sale (of Pixane Photo or a modified version); file `LICENSE` (French text prevails;
  translation `LICENSE.en.txt`).
  Third-party items: `docs\LICENCES_TIERS.md`.
- Tested on an 8 GB NVIDIA graphics card (RTX 3060 Ti). The times given come from this PC.
- Models used: Flux.1 Fill dev (**non-commercial use**; GGUF Q8 version when installed by Pixane Photo, same
  quality), Flux.1 Kontext dev (**non-commercial use**, optional), Flux.1 Schnell (Apache-2.0), LaMa (Apache-2.0),
  RealESRGAN x4plus (BSD-3), SCUNet (Apache-2.0), BiRefNet (MIT), SAM 3.1 (Meta SAM License).
- Engine: ComfyUI (GPL-3.0) and its extensions Inpaint nodes, Inpaint Crop and Stitch, Ultimate SD Upscale
  (GPL-3.0), ComfyUI-GGUF (Apache-2.0).
<!-- /guide -->

## Frequently asked questions

### Are my photos sent over the Internet?
No. The AI runs on your PC. The Internet is only used once, to download the AI engine and the models.

### Why is the AI slow?
AI models are large (Flux Fill: 12 GB). On an 8 GB card, count about one minute per proposal. Pixane Photo only processes the area around the selection, not the whole photo, to go faster.

### I have an AMD or Intel card. Does it work?
Pixane Photo opens and edits (layers, text, crop…), but the AI actions need an NVIDIA card.

### I already have ComfyUI. Do I have to download everything again?
No: the installer looks for it, and the **Browse…** button lets you point to its folder. Pixane Photo then uses it as it is and only offers to download what it is missing (extensions, models), into that ComfyUI's folders, without replacing anything.

### How do I change the language?
**View > Language** menu. Pixane Photo restarts to apply it.

### How do I translate Pixane Photo into my language?
**Preferences > Display > Translate … into another language** (a part that unfolds): create the translation workbook, fill in the
"Translation" column (Excel, LibreOffice or Google Sheets), load it to try it, then send it as an attachment to an
[Issue](../../issues/new). It will be added in a future version and you will be listed among the helpers. Details in the
guide ("Language" in the window part).

### Can I use it at work?
Yes, free of charge, in companies too. It is only forbidden to sell it, rent it or include it in a paid offer. Note: the **Flux Fill** model (Erase, Fill, Expand) is under a non-commercial licence; check that it suits your use.

### How do I uninstall it?
Windows Settings > Apps > Pixane Photo. The uninstaller asks whether to also delete the AI engine and the settings.

## Helpers

Thanks to the people who help Pixane Photo. Everyone whose translation is added is listed here automatically.

<!-- aidants -->
*Nobody yet: would you like to translate Pixane Photo into your language? See
[How do I translate Pixane Photo into my language?](#how-do-i-translate-pixane-photo-into-my-language)*
<!-- /aidants -->

## Development

You need Python 3.11 and [uv](https://github.com/astral-sh/uv).

- `uv venv` then `uv pip install -e .`: prepares the environment.
- `Pixane Photo.bat` (or `.venv\Scripts\python -m pixane photo.jpg`): starts Pixane Photo.
- `construire-installateur.bat`: builds the installer (needs [Inno Setup 7](https://jrsoftware.org/isdl.php)).
- `tests\essai_*.py`: automatic tests (they do not touch your settings).
- `outils\readme.py`: copies the guide (`docs\GUIDE.md`, `docs\GUIDE_en.md`) into the READMEs.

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
