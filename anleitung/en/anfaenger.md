# A.R.G.U.S. for beginners

A.R.G.U.S. (Automated Report Generator & Unified Scanner) helps you report bugs in the Stellaris mod Star Trek: New Horizons (STNH). You describe what happened, and the tool turns it into a finished report. It changes nothing in the mod, the game or your saves. You need Windows, Stellaris, the mod and Discord.

## 1. Download and start

The easiest way is the ready-made package, which means you don't have to install anything:

1. Open [the page with the ready-made packages](https://github.com/Spock55000/STNH-ARGUS/releases/latest) and download `ARGUS_….zip`.
2. Right-click the file and choose “Extract All …”. Pick a folder in your Documents, not “Program Files”: the tool isn't allowed to save anything there.
3. In the ARGUS folder, double-click `_ARGUS_START.bat`, the first file below the folders. Windows may ask, because it isn't signed.

Later you get new versions under **⚙ Settings** at “Maintenance” with **⬆ Check for a new version …**. Your reports stay.

If there is no package there yet, or you'd like to use your own Python:

1. Open [the tool's page](https://github.com/Spock55000/STNH-ARGUS), click “Code” and then “Download ZIP”.
2. Right-click the file and choose “Extract All …”. Pick a folder you're allowed to save in, for example in your Documents.
3. In the new folder, double-click `Starten.bat`.
4. If the free program Python is missing, the window tells you and, after a key press, opens the page for it. Install Python 3.12 or newer. If it asks about “Add python.exe to PATH”, tick the box. Then double-click `Starten.bat` again.

## 2. Which level suits me?

When you start it for the first time, you see three cards:

- **Beginner**: report bugs, step by step. Click **Start here**.
- **Advanced**: search for yourself and manage lots of reports ([guide](fortgeschritten.md)).
- **Expert**: for hunting bugs in the code, needs extra programs ([guide](experte.md)).

![First start: “Welcome to A.R.G.U.S.” with the three cards Beginner, Advanced and Expert, the button “Start here” is highlighted](bilder/anfaenger_1.png)

You can switch at any time with the button at the top right that shows your level. Your report stays. The language is the one Windows uses, and you can change it at the top right.

Then you see **🏠 Start** with three cards: **🐞 Report a bug**, **📋 My reports** and **❓ Briefly explained**. Below them is what is waiting for you.

![Start page for beginners: three cards, below them “Carry on” and “Waiting for you” with a question](bilder/anfaenger_7.png)

The tool looks for the mod and Stellaris itself and never asks you for a folder. It takes the version that is switched on in the Stellaris launcher, otherwise the beta, otherwise the one from the Steam Workshop. If it is not clear what your folder is, it asks once, with two buttons: **From the Steam Workshop** or **Beta from the team**. If STNH is missing altogether, subscribe to the mod in the Steam Workshop and then click **↻ Search again**.

## 3. Your first report

Click **🐞 Report a bug**. **Next ▶** goes to the next of the four steps, **◀ Back** to the previous one.

### Step 1: What happened?

1. **Short title**: for example “Event window shows no empire name”.
2. Below it, write what happened and what you expected instead. Please write in English, as the forum is in English. Text from the game in quotation marks may stay in your own language.
3. **Event ID or text from the game**: the heading of the event window is enough. The event ID is its number. Below, it says how to display it.
4. “Last action”: what you did just before.
5. Picture: in the game press Win + Shift + S, select an area, then click **📋 Image from clipboard** here.

![Step 1 filled in: title “Event window shows no empire name”, two sentences of description in English, a picture is attached](bilder/anfaenger_2.png)

### Step 2: This was found

The tool looks for the event, the newest save, the versions and `error.log`, Stellaris's list of errors. If several events match, click one. If it finds none, that's not a problem. Wrong save? Use **Choose another save …**.

![Step 2 after the search: ticked lines for event, save game, versions, error.log and screenshot, below them the list with two matching events](bilder/anfaenger_3.png)

### Step 3: Check the report

Add empire, year and map if they are missing. The post is shown at the bottom, with a traffic light above it. Orange: something necessary is missing, or the post still contains German text. Grey: something useful is missing. Green: done. If the mod version is missing, a field appears for it. It is shown in the game's main menu. The tool doesn't check what can be seen in your picture.

![Step 3 with a green light: empire, year and map are filled in, below them the finished English post](bilder/anfaenger_4.png)

### Step 4: To Discord

1. Open the bug forum with the button at the top of the window. New to the mod's Discord server? Start with **↗ Invitation to the Discord server** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Press the big button and paste the search words into Discord with Ctrl + V. If the bug has already been reported, reply there instead of posting it again.
3. Press the button again and paste: first the title, then the text, then the attachments. The button always tells you what comes next.
4. In Discord, choose the tags that the button names at the end, and send the post.
5. Right-click your post and choose “Copy Link”. Paste the link into the tool and click **✓ Finish report**.

![Step 4: at the top the buttons for the forum and the invitation, then the big button for the next step, below it the field with the link entered, the tick at “Also report to the public report repo” is set](bilder/anfaenger_5.png)

It also works without Discord: switch off **Use Discord** under **⚙ Settings** → **Messages**. The step is then called “Send the report”, and you only report to the report repo.

### Finally: the report repo

This is the public collection of reports on GitHub. The tick at **Also report to the public report repo** is already set, so a preview opens after **✓ Finish report**.

- All you need is a free GitHub account, nobody has to approve you. **Sign in to GitHub** shows a code, which you type into your browser. The tool never sees your password.
- The report is only sent when you click **🌐 Report publicly**.
- No account: **Finish without the report repo**, and the tool won't ask again.
- You attach pictures and saves yourself afterwards in the browser: **📂 Open folder** shows the files, **↗ Open report** the page. Drag them into a comment there.
- If sending doesn't work, **↗ Form in the browser** gets you to the same place.

![Window “Report to the reports repo”, signed in: preview of the report, at the bottom the button “🌐 Report publicly”](bilder/anfaenger_6.png)

**＋ New report** starts the next one, **💡 New suggestion** is for ideas. If the team has a question, “Start” shows “1 question”. A click shows the question: write an answer, copy it and paste it into the post.

## 4. Where is my data?

Everything is in the tool's folder on your PC, your reports are in `faelle`. So don't delete that folder. Saving happens automatically.

The only things that leave your PC are what you paste into Discord and what you send with **🌐 Report publicly**. Anyone on the internet can read the latter, and it appears under your GitHub name. Before that, your Windows user name is removed from file paths and player names are removed from saves. In logs, the names of fellow players remain.
