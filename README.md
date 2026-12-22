# .github

What [github.com/songbird-fw](https://github.com/songbird-fw) shows, and the defaults for its repositories.

| Path | What it is |
|---|---|
| [`profile/README.md`](profile/README.md) | The organisation page. Its images are in [`songbird-fw/docs/assets/brand`](https://github.com/songbird-fw/songbird-fw/tree/main/docs/assets/brand). |
| [`SECURITY.md`](SECURITY.md), [`CONTRIBUTING.md`](CONTRIBUTING.md) | Used by every repository that has no file of its own |
| [`org/settings.py`](org/settings.py) | Descriptions, topics and links of the organisation and its repositories, and the script that applies them |
| [`assets/`](assets/) | Organisation avatar and social preview cards. GitHub has no API for these: upload them in the settings pages |

`python3 org/settings.py` shows the differences between the file and GitHub. `--apply` writes them.
