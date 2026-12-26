# Changelog

## 0.9.1 (beta)

Security fix. **Please update if you use "Messages off" with "All files", or chose your whole home folder under "Only the folders below".**

In 0.9.0, a command in those two sandbox modes could leave something behind that later ran without the sandbox: in `~/.bashrc`, in autostart, or in place of Penguin Hands itself. By renaming `~/.config` it could also replace the Claude app's settings. Read only and ordinary chosen folders were not affected. "Full" with "All files" and messages on was never a sandbox, and that has not changed.

- Startup files, program folders and tool settings are now read-only in the sandbox. Renaming a folder above them, creating files that did not exist yet, and replacing links no longer get around that.
- New: if a task really needs such a change (`pip install --user`, `~/.gitconfig`, autostart), Claude can ask for it. You see the command in a purple window, and your yes counts for that one command.
- The sandbox no longer sees the Claude app's environment variables, only a short list such as `HOME`, `PATH` and the language.
- 106 new checks in `tests/startup.py`.

Thanks to the person who reported the first two points. Tested live on one PC (Nobara 44, KDE Plasma 6.8.4, bubblewrap 0.12): 22 write attempts refused, everyday work, the purple window (no answer and yes), and the emergency button. The other checks ran with a simulated KDE.

SHA-256 of `penguinhands.py` 0.9.1:
`b415fbe09779b0d1eeee607149c318297099426634de4534ef9e19d1a341ad4f`

## 0.9.0 (beta)

First public version, made with Claude, for Claude. Tested live on one PC (Nobara 44, KDE Plasma 6.8.4): terminal, screenshots, mouse and keyboard, red and orange window,
emergency button, and the profile "Look, don't touch". Before that it was developed and used privately under another name on one PC.

SHA-256 of `penguinhands.py` 0.9.0:
`4f0b6534498fb41bcc658a26f24ba93bf61ea7b5b65fb9486ebbad474781a76c`
