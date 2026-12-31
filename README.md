# Penguin Hands 🐧

**Made with Claude, for Claude.** Gives Claude hands on your Linux PC, but only when you say yes.

You write in the Claude app what you want, in your own words. Claude can then do it on your PC: look, click, type and run commands. Before it starts, a window asks you. No answer means no.

## What's new

**0.9.8:** the orange pointer now goes away by itself a few seconds after Claude has used the mouse. Before, it could stay on the screen in a full-screen game, or when you clicked without moving the mouse. (0.9.7 was not released.)

**0.9.6:** Claude can now also use games and 3D programs that draw their own mouse pointer, drag things with the mouse, and hold a key down. The orange edge never lies over a full-screen game any more, where it could hide the mouse pointer. It also closes a gap in the sandbox, adds a checksum to the installation and has a new page: [when to say no](docs/WHEN-TO-SAY-NO.md). **Please update if you use "Terminal: Full" with chosen folders or with "Messages off".**

**0.9.4:** your mouse pointer turns orange while Claude uses it. It is normal again as soon as you move the mouse. To update, install again; your settings are kept.

**0.9.3:** the orange edge shows only on the screen Claude is working on.

**0.9.2:** "Deleting data" now also asks before a command overwrites a file that is already there, and the red window names the file. It also fixes a stutter of the whole screen while a KDE program started by Claude was open.

**0.9.1, a security update:** a sandboxed command can no longer leave something behind that runs later by itself. **Please update if you have 0.9.0** and use "Messages off" with "All files", or chose your whole home folder.

To update, repeat the [installation](docs/EASY-GUIDE.md#install-it). Your settings are kept. All details: [changelog](CHANGELOG.md).

## Why I made this

I made this for enthusiasts who want to use AI to improve and optimise Linux.

Maybe there is something you don't like, in Linux or in one of its programs. You don't know coding, but you want to change it, add something or improve it. That is what this is for.

## What you can ask for

- "My sound does not work after the update. Find out why."
- "Move the taskbar to the top and make the text bigger."
- "This open-source program has a button I don't like. Help me change it."
- "Which programs slow down the start of my PC?"
- "Clean up my Downloads folder, but show me first what you want to delete."

Claude can make mistakes. Have a backup, and read what the windows ask you.

## How it connects

![Claude, the Claude app, Penguin Hands and your PC](docs/how-it-connects.svg)

1. You chat in the **Claude app** on your PC.
2. Claude has no hands there by itself. It asks **Penguin Hands**, a small program on your PC.
3. Penguin Hands **asks you**, and refuses what you have forbidden.
4. After your yes, it does the work and tells Claude the result.

Penguin Hands opens no door to the internet. Only the Claude app talks to Claude, as it always does. What Claude sees on your PC goes to Anthropic through that app.

## Is it for me?

You need all three:

- Linux with the **KDE Plasma 6** desktop and **Wayland** (Start menu > Info Center shows it)
- the **Claude desktop app** for Linux, with your Claude account
- a few minutes

> **Beta.** So far used on one real PC only: Nobara 44 with KDE Plasma 6.8.4. The Claude app officially supports [Ubuntu and Debian](https://code.claude.com/docs/en/desktop-linux), where Penguin Hands has not been tested yet.

## Install

**New to this?** Follow the [easy guide, step by step](docs/EASY-GUIDE.md).

**Short version:** open Konsole and paste

```bash
curl -fL -o ~/penguinhands.py https://raw.githubusercontent.com/Empition/penguin-hands/main/penguinhands.py
echo "85876cb74f968ea7e7c9424f6dbf0c05ce5889dcd28f4b71cc206e6a4a02abfa  $HOME/penguinhands.py" | sha256sum -c && python3 ~/penguinhands.py install
```

The second line first checks that you got exactly the file that was tested. If it does not match, nothing is installed: reload this page, because there may be a new version, and copy both lines again.

The installer tells you if something is missing, waits until you have closed the Claude app, makes a backup of the app's settings and then opens the settings window. Nothing is allowed until you choose it.

## Set your emergency button

**Do this right after installing.** One key on your keyboard then takes the PC away from Claude at once, whatever it is doing:

1. Open **System Settings > Keyboard > Shortcuts**.
2. Click **Add New > Application...** and choose **Penguin Hands STOP**.
3. Give it a key you never press by accident, for example **Pause**, and click **Apply**.
4. **Try it:** press the key. A message says that Claude is stopped.

What happens when you press it: running commands end, mouse and keyboard are yours again, the orange edge disappears, and every new request is refused. **Claude cannot switch itself on again. Only you can**, in the start menu > **Penguin Hands** > tick **Claude may ask for access** > **Save**.

What it cannot do: undo things that are already done. [More in the easy guide](docs/EASY-GUIDE.md#your-emergency-button).

## What you will see

| Claude wants to start | Claude wants to delete | Claude wants administrator rights |
|---|---|---|
| ![Session window](docs/window-session.png) | ![Red window](docs/window-delete.png) | ![Orange window](docs/window-admin.png) |

- **A purple window** ([picture](docs/window-startup.png)) asks before a sandboxed command may change startup files or installed programs. Your yes counts once.
- **No answer in 30 seconds means no.**
- **An orange edge** shows which screen Claude is working on. It goes away when Claude has not used the screen for about ten seconds, and it is never shown over a full-screen program.
- **An orange mouse pointer** means: Claude is using the mouse. Your PC has one mouse and one keyboard, and you share them. Move the mouse, and the pointer is normal and yours again.

![Two screens: Claude works on the left one, with an orange edge and an orange pointer](docs/orange-pointer.png)

- **Not sure what to answer?** Read [when to say no](docs/WHEN-TO-SAY-NO.md).
- **Stop at any time:** press your [emergency button](#set-your-emergency-button), or start menu > **Penguin Hands STOP**.

---

# For IT professionals

Don't trust it, check it. The whole program is **one readable Python file**, [`penguinhands.py`](penguinhands.py): no compiled parts, no telemetry, no network code, no open ports.

| Document | Content |
|---|---|
| [How it works](docs/HOW-IT-WORKS.md) | architecture, tools, parts of the code, every file written, every program started |
| [Security model](docs/SECURITY-MODEL.md) | what is enforced, what is only a safety net, what is not protected |
| [How to verify it](docs/VERIFY.md) | checks to run before installing, and the tests |
| [Reporting a security problem](SECURITY.md) | privately, please |
| [Contributing](CONTRIBUTING.md) | what helps most |

**In one paragraph:** a local MCP server over stdio, started by the Claude desktop app. The terminal runs bash, inside bubblewrap when the settings are restricted. Input goes through KDE's `org.freedesktop.portal.RemoteDesktop`, screenshots through Spectacle, administrator commands through polkit with your password every time. Every tool call needs a session the user has approved.

**Please note before you choose "Full" with "All files":** that mode is **not a sandbox**. Its limits read the text of a command and can be tricked. Read only, chosen folders and "messages off" are enforced by the kernel. (Versions before 0.9.1 had a [gap](CHANGELOG.md) there. Please update.)

It was written with Claude and has **not** had an independent security review. If you can do one, please do.

### Settings

![Settings window](docs/window-settings.png)

| Setting | Choices |
|---|---|
| Terminal | Off / Read only / Full |
| Personal files | Off / Only the folders you list / All |
| Data of message and e-mail apps | Off / On |
| Screen | Off / View only / View, mouse and keyboard |
| Administrator commands | Off / Ask for my password every time |
| Ask me again before | Every change / Deleting data / Nothing |
| Longest session | 15 minutes to 4 hours |
| Never touch | paths or words that are always refused |

### Commands

```text
penguinhands settings        choose what Claude may use
penguinhands off | on        emergency stop | allow Claude to ask again
penguinhands status          what is allowed now
penguinhands check           is everything installed?
penguinhands log             the last 40 actions, with every question and answer
penguinhands uninstall       take it out of the Claude app, keep the settings
penguinhands uninstall all   remove it completely
```

The program is installed as `~/.local/bin/penguinhands`.

### Known limits

- KDE Plasma on Wayland only. No GNOME, no X11.
- The screen tool cannot type into terminal windows.
- In games that draw their own pointer, Claude has to look after every movement, because games speed up long movements. So it is slow there. It is made for menus and settings, not for playing, and it must not be used in online games.
- A full-screen program may cover the question window. You still get a sound and a notification, and no answer means no.
- An image in the clipboard is lost when Claude types text. Text is put back.
- Scrolling on Plasma 6.9 is prepared from KDE's source code, but not tested.

---

## Licence

**Free for the community. Not for sale.**

- You may use it, read the code, change it, improve it and share it, for free.
- **Nobody may sell it**, or sell a product or service that is mainly this program.
- **One exception:** Anthropic may include it in its own products, if it charges nothing extra for it.
- No warranty.

The [full licence](LICENSE) is the MIT License with the Commons Clause and a permission for Anthropic. Because it forbids selling, it is officially "source available" and not "open source".

Independent project, not made, approved or supported by Anthropic. "Claude" is a trademark of Anthropic, used here only to say what this program works with.
