# Changelog

## 0.9.8 (beta)

**The orange pointer no longer stays on the screen.**

- **Cause:** KDE's window manager numbers small scripts by counting them. When an earlier script has been taken out, a new one can get a number that is still in use, and then it never starts. So Penguin Hands sometimes was not told that you had moved the mouse, or that a game was in full screen: the orange pointer stayed, and the orange edge lay over the game. Now it makes sure that its script has a number of its own.
- The orange pointer also goes away by itself now, because a game can hold the mouse, so that it never moves: 5 seconds after Claude has let go of the mouse, over a full-screen program after 1.5 seconds. Moving the mouse still removes it at once.
- The orange edge no longer takes itself for a full-screen program.
- 0.9.7 was not released.

Tested on one PC (Nobara 44, KDE Plasma 6.8.4, NVIDIA, two monitors): on the desktop the orange pointer goes away by itself, and sooner when the user moves the mouse. In Kingdom Come: Deliverance II with Proton, full screen, main menu: no orange edge over the game, and the orange pointer is gone after about two seconds. The clash of KWin's script numbers was made on purpose on that PC, and all scripts ran. Other games and other versions of Plasma were not tested.

SHA-256 of `penguinhands.py` 0.9.8:
`65b3e80c5570b263145d372d59b32694303aeff91110de18c17a4e7ea656ab0d`

## 0.9.6 (beta)

**Claude can use games and 3D programs that draw their own mouse pointer, drag things, and hold keys.** This version also contains everything from 0.9.5, which was never released on its own.

- **Games:** the new tool `game_mouse` moves the mouse by a distance instead of to a place. Menus of games such as Cyberpunk 2077 can be used that way. It does nothing when the mouse is on another screen.
- **Drag:** `click` can hold the button and let go at a second place, for example to move a window or a slider.
- **Hold:** `press_key` can hold a key for up to 10 seconds, `game_mouse` can hold a button.
- **Keys:** the right Shift, Ctrl and Alt keys can be used.
- **Safety:** whatever is held down is let go at once by the emergency button, by Stop in the chat and at the end of the session.
- **Online games:** Claude is told never to play for you there. Automatic play can get your account banned.

Tested on one PC (Nobara 44, KDE Plasma 6.8.4, NVIDIA, two monitors) in Cyberpunk 2077 with Proton, single player, full screen: the main menu with `game_mouse`, walking with a held key, the inventory, no orange edge over the game. On the desktop: dragging a window with `click`. While the game holds the mouse, `click` does nothing and says so. Known limit: the game speeds up long movements, so short ones with a look in between work best. Letting go at the emergency button and at Stop in the chat was tested with a simulated desktop, not in a real game. Dragging inside a game and other games were not tested.

SHA-256 of `penguinhands.py` 0.9.6:
`3e7c23c4d870724f00ef00fa946d294d469cf47e3abdea1cdb6669a329f93633`

## 0.9.5 (beta, not released on its own)

**The mouse stays visible in games, and the sandbox is closed towards the desktop.**

- **Games:** the orange edge was a layer over the whole screen, also over a full-screen game, where the user could not see the mouse pointer. Now a screen with a full-screen program (or a borderless one that fills the screen) gets no edge, and on every other screen the edge goes away about ten seconds after Claude's last look, click or key there.
- **Sandbox:** with "Terminal: Full" and restricted files, the sandbox shares the network with the PC, and Linux's "abstract" sockets belong to the network. A command could reach the desktop's X11 socket that way, and a D-Bus that listens on such a socket. Where the desktop accepts such a connection without a key, the command could press keys and buttons without a question. On the test PC, KDE refused it. Landlock now closes all of them. This needs Linux 6.12 or newer; `penguinhands check` tells you. "Read only" was never affected, nor were the normal D-Bus and Wayland sockets. Thanks to the reader whose review led to this.
- **Sign:** only KDE's window manager can tell the orange arrow that the mouse was moved. Before, any program of yours could.
- **Installation:** the guide checks the file's checksum before it installs. This finds a damaged or wrong download. It does not help if someone takes over the GitHub account.
- **New page:** [when to say no](docs/WHEN-TO-SAY-NO.md).

Tested on one PC (Nobara 44, KDE Plasma 6.8.4, kernel 7.3.8, two monitors) in Red Dead Redemption 2 with Proton, full screen: no edge over the game, KDE's screenshots with the pointer show the user's normal pointer in the main menu and in the pause menu, the game reacts to the mouse, the orange pointer goes away when the user moves the mouse, and nothing is clicked while the game holds the mouse. In Cyberpunk 2077, there was no edge either and the user could move and select normally with a session open, but that game ignored `click`; see `game_mouse` in 0.9.6. Other games were not tested. The sandbox was tested with a real D-Bus on an abstract socket, and on this PC against KDE's own X11 socket.

SHA-256 of `penguinhands.py` 0.9.5:
`5cae474cdcc9e7819f81990101db310af1b8b2d68223ff784db65590a60b0ad2`

## 0.9.4 (beta)

**The mouse pointer turns orange while Claude uses it.**

- There is one pointer again, not two. It turns orange, glides to its target and stays where Claude left it. When you move the mouse, it is normal again.
- It no longer jumps back after a click. Menus and hints that need the mouse stay open, so the option `stay` is gone.
- How: KDE's own effect "Hide Cursor" hides the normal pointer and the orange arrow takes its place. The effect is on only while the pointer is orange. Your KDE settings are not changed, and if you use this effect yourself, it stays on.
- Limits: during the click itself, the normal pointer can be seen for a moment. If you click without moving the mouse, the normal pointer appears on top of the orange one until you move it. The program in front gets one key press without a meaning; a "press any key" screen could react to it. Before Plasma 6.2, the normal pointer stays visible on top of the orange arrow.

Tested on one PC (Nobara 44, KDE Plasma 6.8.4, two monitors): click, right click, menus, scrolling and typing; the pointer is normal again when the user moves the mouse. The movement check was also tested in KWin 5.27 with 60 random actions. A game that holds the mouse was only simulated.

SHA-256 of `penguinhands.py` 0.9.4:
`4a5bab883ad78aa364345d69b1bf0dd20730db9cddbc0e493e671abb9beeaac8`

## 0.9.3 (beta)

**Claude has its own orange mouse arrow, and only the screen it is working on has the orange edge.**

- The edge moves with Claude from screen to screen. The other screens get nothing drawn on them any more.
- The ring around the mouse is gone. Claude's mouse is a normal arrow, but orange. It glides to its target and disappears 4 seconds after the last action.
- Your mouse stays where it is. KDE has only one real pointer, so Claude borrows it for a click (about a tenth of a second), then puts it back. If you are moving the mouse, it first waits for a pause, at most 1.5 seconds.
- Before every click, Claude checks that the pointer really arrived. If a full-screen game is holding the mouse, nothing is clicked.
- Limits: a click still gives its window the keyboard. If you hold a mouse button down while Claude clicks, the two can disturb each other.
- New option `stay` for clicks: leaves the pointer there, for menus that close when the mouse leaves them.
- 25 new checks in `tests/pointer.py`.

Tested live on one PC (Nobara 44, KDE Plasma 6.8.4, two monitors): edge on one screen only, click, double click, scrolling, typing, a menu inside a menu. The pointer came back to the same pixel every time, after 0.09 to 0.15 seconds. Also tested in KWin 5.27 with two virtual screens. A game that holds the mouse was only simulated.

SHA-256 of `penguinhands.py` 0.9.3:
`a4b79ac05905cae7efc598d0c94383f280364cf75e998ae2adbb9173cacd282a`

## 0.9.2 (beta)

**"Deleting data" now also asks before a command replaces a file that is already there.** The red window said "delete or overwrite", but for commands like `echo > file`, `mv`, `cp`, `tee` or `sed -i` it did not appear.

- The red window names the files that would be replaced, where it can.
- No question for new files, for adding to the end of a file, for `sed -i.bak`, or for files Claude wrote itself and nobody has changed since.
- **Fixed: the whole screen could stutter** (visible in videos) while a KDE program that Claude had started, such as the file manager, was open. Two settings were missing for it, so KDE rebuilt its program list again and again. **To get this fix, install again; copying the file is not enough.**
- 121 new checks in `tests/overwrite.py`: what must ask, and everyday commands that must not.

The idea came from [Kamvia](https://github.com/Kamvia) in pull request #1. Thank you! The code here is a new version of it. Tested live on one PC (Nobara 44, KDE Plasma 6.8.4): new files and own files without a question, the red window with no and with yes, and the stutter: no rebuilds of the program list any more.

SHA-256 of `penguinhands.py` 0.9.2:
`a597d0d606ff0c179145fbf2e0506a70bcb80e62991fb8c69e4892a4c57cd159`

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
