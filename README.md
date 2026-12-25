# ajoshp.com

A Hugo site. `hugo server` shows it locally; a push to `main` publishes it.
The videos of the Actuate page are listed in `data/videos.yaml`.


## The manual

The chapters of `/manual/` are imported from a folder of Markdown files named `NN-name.md`, with
their pictures in `images/`:

    python scripts/import_manual.py <folder>

It writes `content/manual/` (all of it but `_index.md`), and removes chapters that are no longer
in the folder. The parts and their chapters are listed in `data/manual.toml`.

The import refuses text that must not be public: personal folders, drive paths, e-mail addresses,
private network addresses, user names, and the words of `private-words.txt` (one regular
expression a line; the file is ignored by git and must exist). Example values that are allowed
are listed at the top of the script. To see the pages before that is settled:

    python scripts/import_manual.py <folder> --preview
    hugo server --config config.toml,manual-preview.toml

The preview is written to `.manual-preview/`, which git ignores and the published site never
reads. The script needs Python 3.11 or later and no packages.
