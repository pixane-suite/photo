## Are my photos sent over the Internet?
No. The AI runs on your PC. The Internet is only used once, to download the AI engine and the models.

## Why is the AI slow?
AI models are large (Flux Fill: 12 GB). On an 8 GB card, count about one minute per proposal. Pixane Photo only processes the area around the selection, not the whole photo, to go faster.

## I have an AMD or Intel card. Does it work?
Pixane Photo opens and edits (layers, text, crop…), but the AI actions need an NVIDIA card.

## I already have ComfyUI. Do I have to download everything again?
No: the installer looks for it, and the **Browse…** button lets you point to its folder. Pixane Photo then uses it as it is and only offers to download what it is missing (extensions, models), into that ComfyUI's folders, without replacing anything.

## Can I use files and plugins from other programs (Photoshop, GIMP, Krita…)?
Partly. Yes for .psd pictures (with their layers), .abr brushes, .pat patterns and .aco swatches. No for .atn actions, .8bf filters, scripts and .ai or .psb
files. From GIMP and Krita: .ora pictures, brushes, patterns and palettes. The full list is in the guide,
part [Files from other programs](#files-from-other-programs-what-works-and-what-does-not).

## How do I change the language?
**View > Language** menu. Pixane Photo restarts to apply it.

## How do I translate Pixane Photo into my language?
**Preferences > Display > Translate … into another language** (a part that unfolds): create the translation workbook, fill in the
"Translation" column (Excel, LibreOffice or Google Sheets), load it to try it, then send it as an attachment to an
[Issue](../../issues/new). It will be added in a future version and you will be listed among the helpers. Details in the
guide ("Language" in the window part).

## Can I use it at work?
Yes, free of charge, in companies too. It is only forbidden to sell it, rent it or include it in a paid offer. Note: the **Flux Fill** model (Erase, Fill, Expand) is under a non-commercial licence; check that it suits your use.

## How do I uninstall it?
Windows Settings > Apps > Pixane Photo. The uninstaller asks whether to also delete the AI engine and the settings.
