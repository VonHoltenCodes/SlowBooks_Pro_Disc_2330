<p align="center">
  <img src="assets/disc-printed.jpg" alt="A photo of a printed disc on a dark surface: the donut label, golden dough with pink icing and sprinkles, the SlowBooks Pro turtle logo on a cream tag, The Baker's Dozen in white script, Version 2.33.0, Install Disc, and the No. line still blank." width="560">
  <br>
  <sub>Straight off the printer.</sub>
</p>

The artwork it was printed from:

<p align="center">
  <img src="label/print/2-donut-preview-900.png" alt="The disc label, drawn as a donut: golden dough with pink icing and sprinkles, the SlowBooks Pro turtle logo on a cream bakery tag, The Baker's Dozen in white script, Version 2.33.0, Install Disc, slowbookspro.com, and a small stub reading No. with a blank line for a hand-written number. Around the rim: Thirteen periods to the year, baked December 2026; Free and source-available; Windows, macOS, Linux." width="360">
</p>

<h1 align="center">SlowBooks Pro 2.33.0 · The Install Disc</h1>

<p align="center">
  <b>The Baker's Dozen. Released December 19, 2026.</b><br>
  One compact disc. Three systems. No internet needed. No account. No bill.
</p>

---

## Fresh today

[SlowBooks Pro](https://www.slowbookspro.com) is free and source-available accounting
that runs on your own computer. Version 2.33.0, the 2027 Edition, lets a company keep
its year in thirteen four-week periods. Thirteen is a baker's dozen, and that is where
the disc's name and its donut label come from.

It is a real install disc, the kind that came in a box in 1996: a label you print
straight onto the disc, a launcher that asks what you want to do, and every installer
sitting right there on the disc. Nothing on it calls a server to finish the job.
(One footnote: a Windows PC that lacks Microsoft's WebView2 runtime gets it from
Microsoft during the install. Most already have it.)

```
 ┌────────────────────────────────────────────┐
 │  IN THE BOX                    No. ______  │
 │  SlowBooks Pro 2.33.0  ·  December 2026    │
 │  - - - - - - - - - - - - - - - - - - - - - │
 │  Windows installer                ON DISC  │
 │  Windows portable                 ON DISC  │
 │  macOS disk image                 ON DISC  │
 │  Linux, from source               ON DISC  │
 │  Every guide, readable offline    ON DISC  │
 │  Checksums for all of it          ON DISC  │
 │  - - - - - - - - - - - - - - - - - - - - - │
 │  TOTAL                              $0.00  │
 └────────────────────────────────────────────┘
```

## Where it stands

| | |
|---|---|
| **Ready** | **The label.** Design 2, the donut, "The Baker's Dozen", print-ready in [`label/print/`](label/print/). |
| **Ready** | **The launcher.** The 2.32.0 disc's launcher, in this label's colors, signed by the publisher. In [`launcher/`](launcher/). |
| **Ready** | **The disc builder.** Takes the 2.33.0 release files byte for byte, checks them against the release's own checksums, and cuts the image. In [`disc/`](disc/). |
| **Ready** | **The disc image.** The first pressing, with the signed launcher, is on the [releases page](https://github.com/VonHoltenCodes/SlowBooks_Pro_Disc_2330/releases): the image, its checksum and the label. |

## The label

The print file is [`label/print/2-donut-120mm.pdf`](label/print/2-donut-120mm.pdf): a
120 × 120 mm page at 600 dpi. The art is a 118 mm circle with the hub left bare, so it
prints straight onto an inkjet-printable disc. No sticker.

| File | What it is |
|---|---|
| [`label/print/2-donut-120mm.pdf`](label/print/2-donut-120mm.pdf) | The print file |
| [`label/print/2-donut-120mm.png`](label/print/2-donut-120mm.png) | The same thing as a picture, 2835 × 2835 px |
| [`label/print/2-donut-proof-guides.png`](label/print/2-donut-proof-guides.png) | The art with the safe-band circles drawn on it |
| [`label/concepts/2-donut.html`](label/concepts/2-donut.html) | The label as drawn, made by [`make_concepts.py`](label/concepts/make_concepts.py) |
| [`label/concepts/render_print.py`](label/concepts/render_print.py) | Renders the print files |

The other three designs in [`label/concepts/`](label/concepts/) were drafts for
choosing; this disc does not use them.

**To print it:** use your printer's disc tray, a 120 × 120 mm page, and no scaling.
Print on the blank disc first, let the ink dry, then burn. On a Canon PIXMA with a
disc tray, from Linux:

```sh
lp -d YOUR_PRINTER -o media=120x120mm -o InputSlot=Disc \
   -o MediaType=Com.canonMtdisca -o print-scaling=none \
   -o print-color-mode=color -o cupsPrintQuality=High label/print/2-donut-120mm.pdf
```

The small stub at three o'clock says **No.** and then nothing. That part is yours.
A fine permanent marker does it.

## Build your own image

[`disc/README.md`](disc/README.md) has the steps, from fetching and checking the
release files to writing the image, burning it to a CD and checking a burned disc.
In short:

```sh
make -C launcher
python3 disc/build_disc.py --tag v2.33.0
python3 disc/check_links.py disc/build/SlowBooks_Pro_2.33.0.iso
```

On the disc:

```
autorun.inf          Windows offers to run the launcher
SlowBooksPro.exe     the launcher
Start Here.html      open it in any web browser
Windows/             the installer and the portable zip
macOS/               the disk image, for Apple silicon
Linux/               the source and the install guide
Guides/              every guide, readable offline
LICENSE.txt  README.txt  SHA256SUMS.txt
```

## What's in the repo

| Folder | What it is |
|---|---|
| [`label/`](label/) | The four label drafts, the scripts that draw them, and the print files |
| [`launcher/`](launcher/) | The Windows launcher: a small window in C, its art and `autorun.inf` |
| [`disc/`](disc/) | The disc builder: release files, offline guides, Start Here, the image |
| [`.github/workflows/`](.github/workflows/) | Checks for every change, and the workflow that signs the launcher and cuts the image |
| [`docs/`](docs/) | How the launcher's code signing is set up |
| [`assets/`](assets/) | The logo, and a photo of a printed disc |
| [`tools/fonts/`](tools/fonts/) | The fonts, with their licenses |

## What it installs

The same SlowBooks Pro 2.33.0 as the download, because it is the download: the
installers on the disc are the released files, copied, never rebuilt. The checksums
on the disc match the ones the release publishes.

- **Windows:** the installer, and a portable version that needs no install.
- **macOS:** the disk image, for Apple silicon.
- **Linux:** the source at the 2.33.0 tag, with the install guide beside it.

Once it is installed, the program looks after itself. It checks for a newer version
and tells you when there is one.

## What it costs

Nothing. SlowBooks Pro is free and source-available, and so is this disc: make one,
give one away, keep one on the shelf. The terms are the product's own
[license](https://github.com/VonHoltenCodes/SlowBooks-Pro-2026/blob/main/LICENSE),
which in short says use it, share it, and don't sell it.

The lettering is set in Yellowtail, Fredoka and JetBrains Mono. Their licenses, and
those of the other fonts the label drafts use, are in [`tools/fonts/`](tools/fonts/).

<p align="center">
  <br>
  <b>slowbookspro.com</b><br>
  <sub>Thirteen periods to the year.</sub>
</p>
