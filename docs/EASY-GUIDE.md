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
| You send the helper home | You press **STOP** |

If you don't open the door, nobody comes in. **No answer in 30 seconds means no.**

## Before you start

1. **Is it the right desktop?** Open the start menu, type `Info Center` and open it. It should show **KDE Plasma 6** and **Wayland**. If not, Penguin Hands does not work on this PC.
2. **Is the Claude app installed?** You need the desktop app, not the web page. Sign in once.
3. **Do you have a backup** of your important files? Claude can make mistakes, like everyone.

## Install it

1. Open the start menu, type `Konsole` and open it. This is a window for typing commands.
2. Copy this line, click into Konsole, press **Ctrl+Shift+V** and then **Enter**. It downloads one file:

   ```bash
   curl -L -o ~/penguinhands.py https://github.com/Empition/penguin-hands/releases/latest/download/penguinhands.py
   ```

3. Do the same with this line. It installs it:

   ```bash
   python3 ~/penguinhands.py install
   ```

4. Read what Konsole says:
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

Make sure **Claude may ask for access** is ticked. Click **Save**.

You can change this at any time: start menu > **Penguin Hands**.

## Use it

1. Start the Claude app.
2. Write what you want, for example: *Please check how much free space my PC has.*
3. A window asks if Claude may start. Click **Allow**.
4. The edge of your screen turns orange. That means: Claude has access now.
5. When Claude has finished, the orange edge disappears.

## Stop it

Start menu > **Penguin Hands STOP**. Everything ends at once.

It is even better on a key:

1. Open System Settings > **Shortcuts**.
2. Click **Add New** > **Command**.
3. Type `~/.local/bin/penguinhands off`
4. Choose a key, for example **Pause**.

To let Claude ask again: start menu > **Penguin Hands**, tick **Claude may ask for access**, **Save**.

## Good habits

- Close windows Claude should not see, for example your bank or private messages.
- Read the **red** and **orange** windows before you click yes.
- If you are not sure, click **Don't allow** and ask Claude to explain.
- Never type a password into the chat.

## If something does not work

| Problem | What to do |
|---|---|
| Claude says it has no such tool | Quit the Claude app completely, start it again, and write in a **new** chat |
| "Control is OFF" | Start menu > Penguin Hands, tick **Claude may ask for access**, Save |
| No window appears | Look at all monitors. No answer means no, so nothing has happened. Ask Claude to try again |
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
