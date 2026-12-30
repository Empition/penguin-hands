# Security model

What Penguin Hands protects against, what it does not, and why.

## The idea

Claude can misunderstand you, make mistakes, or be misled by text on a web page or in a file. Penguin Hands assumes that this will happen some day and limits what follows from it.

## Really enforced

| Rule | How |
|---|---|
| No tool works before you click Allow | every tool passes `Server.need` first |
| No answer, a crash or a broken window means no | only the exact answer `allow: true` from the window counts |
| Claude cannot click the question itself | the server handles no other tool while a question is open |
| Claude cannot open the settings and change them with the mouse | opening the settings ends the session first |
| Read only, chosen folders, messages off | Linux kernel, through bubblewrap |
| Nothing from the sandbox starts by itself later | startup files, program folders and tool settings are read-only there, and so are the folders' names. Changing them needs your yes in a purple window, for one command |
| The sandbox does not see the Claude app's variables | only a short list is passed on (`ENV_KEEP`) |
| No network in Read only | the sandbox has no network |
| The sandbox cannot use the desktop (D-Bus, Wayland, X11) | its sockets in `/run` and `/tmp` are not there; "abstract" sockets are closed by Landlock, from Linux 6.12 on |
| Nothing seems saved that is not | hidden places in the sandbox are read-only, so saving there fails instead of vanishing |
| Administrator rights only with your password | polkit's own window; Penguin Hands never sees the password |
| Emergency stop | checked every 20 milliseconds while a command runs, and before every click and key |
| Session length | checked at the same places |

## Only a safety net

With **Terminal: Full** and **All files**, a command runs with your normal user rights. The rules for passwords, login files, "Never touch", deleting and Penguin Hands's own files then only **read the text of the command**. That catches mistakes and honest attempts. It does **not** stop someone who hides a command on purpose, for example inside a script or an encoded text.

"Deleting data" includes replacing the content of a file that is already there, for example with `>`, `mv`, `cp`, `tee`, `sed -i` or `unzip -o`. The red window names the files where it can. It does not ask for new files, for adding to the end of a file, for `sed -i.bak` (which keeps the old file), or for files that Claude wrote itself in the same run of the Claude app and that nobody has changed since. Programs with their own way of writing files, for example an office program, are not recognised.

The text check is also strict in the other direction: a harmless command that merely contains the word `sudo` is refused.

**If you need a hard limit, choose Read only or Only the folders below.**

## Not protected

- **Programs you start yourself.** A sandboxed command can still change files in the folders it may write to, for example a script in a project. If you run that script later, it runs with your rights. The list of startup places (`STARTUP_FILES`, `STARTUP_DIRS`) covers the common ones and cannot be complete.
- **Services on this PC.** With "Terminal: Full", the sandbox has a network, so it can reach programs that listen on this computer.
- **Abstract sockets on older systems.** Before Linux 6.12, or if `bwrap` is installed with root's rights (setuid), "Terminal: Full" can reach them. `penguinhands check` shows a note then. "Read only" is not affected.
- **Stand-ins.** While a command runs in a sandbox that may write to your home folder, empty stand-ins for missing startup files exist there, for example a folder `bin`. They are removed right after it, or after a crash at the next start.
- **A replaced link** (for example `~/.bashrc` that points to a dotfiles folder) is put back right after the command, not prevented during it.
- **An edge that is always visible.** The orange edge shows where Claude is active now, not that a session is open. It is not shown over full-screen programs.
- **What is on your screen.** With the screen on, Claude sees everything visible, including messages. Close what it should not see.
- **Programs with mouse and keyboard.** With "View, mouse and keyboard", Claude can use any open program, for example a file manager or a terminal window. The red question belongs to the terminal tool only and does **not** appear for a deletion made with the mouse. Claude can also drag files with the mouse, which can move them.
- **Games.** With `game_mouse`, nobody can check where the game's own pointer is before a click. Claude is told to look at a picture first.
- **What Claude sees goes to Anthropic** through the Claude app, as with everything you send there.
- **System files** can be read in all terminal modes, as any program of yours can read them.
- **Other programs on your PC.** Penguin Hands does not defend against malware that already runs as your user.
- **Mistakes in what you approve.** If you click yes to a wrong command, it runs.

## Always blocked in the terminal

SSH and GPG keys, KDE wallet and keyrings, browser profiles, the Claude app's settings, saved logins of common tools (Git, GitHub, Docker, AWS, Azure, Google Cloud, Kubernetes, npm, PyPI, rclone, Codex), Bitwarden, password-store and KeePass files. In the restricted modes the sandbox hides the ones with a known location. In Full mode it is the text check. The full list is in `SECRET_DIRS`, `SECRET_FILES` and `SECRET_TEXT`. It cannot be complete.

## Sensible use

1. Start with **Look, don't touch**.
2. Give the emergency stop a key and try it once.
3. Keep "Ask me again before" on **Deleting data** or **Every change**.
4. Read the command in the red and orange windows before you click. See [when to say no](WHEN-TO-SAY-NO.md).
5. Have a backup.
