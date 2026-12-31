# Easy guide

For everyone. You need no knowledge of programming.

## What is this?

Claude is an assistant you chat with. Normally it can only give you advice, and you do the work.

With **Penguin Hands**, Claude can do the work on your Linux PC itself. It can look at your screen, click, type and run commands.

Think of a helper who visits you at home:

| At home | On your PC |
|---|---|
| The helper rings the bell | A window asks: may Claude start? |
| You open the door, or you don't | You click **Allow** or **Don't allow** |
| You say which rooms are off limits | You choose it in the settings |
| "May I throw this away?" | The **red** window |
| "May I use your keys?" | The **orange** window, plus your password |
| You send the helper home at once | You press your **emergency button** |

If you don't open the door, nobody comes in. **No answer in 30 seconds means no.**

## Before you start

1. **Is it the right desktop?** Open the start menu, type `Info Center` and open it. It should show **KDE Plasma 6** and **Wayland**. If not, Penguin Hands does not work on this PC.
2. **Is the Claude app installed?** You need the desktop app, not the web page. Sign in once.
3. **Do you have a backup** of your important files? Claude can make mistakes, like everyone.

## Install it

1. Open the start menu, type `Konsole` and open it. This is a window for typing commands.
2. Copy this line, click into Konsole, press **Ctrl+Shift+V** and then **Enter**. It downloads one file:

   ```bash
   curl -fL -o ~/penguinhands.py https://raw.githubusercontent.com/Empition/penguin-hands/main/penguinhands.py
   ```

3. Do the same with this line. It checks that you got exactly the file that was tested, and then installs it:

   ```bash
   echo "65b3e80c5570b263145d372d59b32694303aeff91110de18c17a4e7ea656ab0d  $HOME/penguinhands.py" | sha256sum -c && python3 ~/penguinhands.py install
   ```

4. Read what Konsole says:
   - **The line ends with `OK`** (or the same in your language): it is the right file.
   - **"FAILED"** or "did NOT match": nothing was installed. Reload this page, because there may be a new version, and begin again with step 2. If it fails again, don't install it, and [tell me](https://github.com/Empition/penguin-hands/issues).
   - **"Some parts are missing"**: copy the line it shows you, press Enter and type your password. You don't see the password while you type; that is normal. Then repeat step 3.
   - **"Please quit the Claude app"**: right-click the Claude icon near the clock and choose **Quit**.
5. The settings window opens.

## Choose what Claude may do

If you are new, click **Look, don't touch**. Then click **Add folder...** and choose one folder Claude may read. Claude can now look and explain, but change nothing.

| Button | What it means |
|---|---|
| Everything off | Claude may do nothing |
| Look, don't touch | Claude sees the screen and reads the folders you choose. It changes nothing |
| Screen only | Claude can also use the mouse and the keyboard |
| Full access | Claude can do almost everything, with questions before deleting and for administrator rights |

Under the buttons you read **Selected now: ...** Check that it is what you wanted. Make sure **Claude may ask for access** is ticked. Click **Save**.

You can change this at any time: start menu > **Penguin Hands**.

**One more thing before you start: set up [your emergency button](#your-emergency-button).** It takes one minute.

## Use it

1. Start the Claude app.
2. Write what you want, for example: *Please check how much free space my PC has.*
3. A window asks if Claude may start. Click **Allow**.
4. The edge of one screen turns orange. That means: Claude has access now, and this is the screen it is working on. When it changes to another screen, the edge goes with it. If Claude does not need the screen for about ten seconds, the edge goes away until it does. Over a full-screen game or video there is no edge.
   When Claude uses the mouse, the pointer turns orange. Move the mouse, and it is normal and yours again. You share one mouse and one keyboard, so it is best not to click or type while Claude is clicking or typing.
5. When Claude has finished, it ends its access. You can end it yourself at any time with your emergency button.

## Your emergency button

Like the red button on a machine: one key, and Claude has no more access to your PC. Set it up **before** you use Claude for the first time.

### Set it up

1. Open **System Settings** and go to **Keyboard > Shortcuts**.
2. Click **Add New**, then **Application...**
3. Type `Penguin` in the search field, choose **Penguin Hands STOP** and confirm.
4. Click **Penguin Hands STOP** in the list. Under **Custom shortcuts**, click **Add...** and press the key you want.
5. Click **Apply**.

**Which key?** One you never press by accident and find without looking. **Pause** is a good one. No Pause key, for example on a laptop? Try **Meta+Esc** (the Windows key and Esc). If KDE says that a key is already in use, choose another one.

### Try it

1. Press your key. The message **"STOPPED. Claude has no access until you switch it on again."** appears.
2. Try it once more while Claude is working, for example during a harmless question. Claude must stop and tell you in the chat that it has no access.

If nothing happens, check in the Shortcuts window that the key is really shown at **Penguin Hands STOP** and that you clicked **Apply**.

### What it does

| When you press it | |
|---|---|
| Commands that are running | end at once, also those in the background |
| Mouse and keyboard | Claude can no longer use them |
| Screen | Claude can no longer see it |
| New requests from Claude | are refused, without asking you |
| Things already done, for example a deleted file | are **not** undone |
| Programs Claude opened for you, for example a text editor | usually stay open, so you lose no work |

### Forgot the key?

Start menu > **Penguin Hands STOP** does the same.

### Switch it on again

Claude cannot do this. Only you can: start menu > **Penguin Hands**, tick **Claude may ask for access**, **Save**.

## Good habits

- Close windows Claude should not see, for example your bank or private messages.
- Read the **red** and **orange** windows before you click yes. [When to say no](WHEN-TO-SAY-NO.md) helps you decide.
- If you are not sure, click **Don't allow** and ask Claude to explain.
- Never type a password into the chat.
- In online games, let Claude do nothing. Automatic play can get your account banned.

## If something does not work

| Problem | What to do |
|---|---|
| Claude says it has no such tool | Quit the Claude app completely, start it again, and write in a **new** chat |
| "Control is OFF" | Start menu > Penguin Hands, tick **Claude may ask for access**, Save |
| No window appears | Look at all monitors. No answer means no, so nothing has happened. Ask Claude to try again |
| Konsole shows many lines that begin with `kf.kio` | Harmless messages from KDE's folder window. Ignore them |
| Anything else | Type `~/.local/bin/penguinhands check` in Konsole. It shows what is missing |

## Remove it

Quit the Claude app. Then paste this into Konsole:

```bash
~/.local/bin/penguinhands uninstall all
```

This removes the program, its settings and its log.

## Words

| Word | Meaning |
|---|---|
| Terminal, Konsole | a window where you type commands instead of clicking |
| Command | one line that tells the PC what to do |
| Administrator | the right to change the system itself |
| Session | the time from **Allow** until Claude has finished or you stop it |
| Log | the list of everything Claude has done |
