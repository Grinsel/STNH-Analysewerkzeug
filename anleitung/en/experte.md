# A.R.G.U.S. for experts

> This guide only adds what the Expert level offers on top. The window, bug hunting, bug report, reports, report repo, test plan and settings are covered in the [guide for advanced users](fortgeschritten.md) and apply here just the same.

For hunting bugs in the mod's code, with AI if you like.

The principle: whatever is in the report has either been tested in the game or is backed up by the files. The AI helps with searching and explaining; it decides nothing. Fixes are tried out in a small mod of their own, and the mod itself stays unchanged.

At this level you can write in your own language, and the report is translated at the end. Buttons, areas, fields and tick boxes are shown in bold.

- [1. Setting up Expert](#1-setting-up-expert)
- [2. The window at this level](#2-the-window-at-this-level)
- [3. Analysis with AI](#3-analysis-with-ai)
- [4. Bug report with AI and translation](#4-bug-report-with-ai-and-translation)
- [5. Many drafts with AI](#5-many-drafts-with-ai)
- [6. Claude and the developers' answers](#6-claude-and-the-developers-answers)
- [7. Test mod](#7-test-mod)
- [8. Localisation](#8-localisation)
- [9. Texts & preview](#9-texts--preview)
- [10. Events & flags](#10-events--flags)
- [11. MIDAS, the full check](#11-midas-the-full-check)
- [12. Compare Stellaris versions](#12-compare-stellaris-versions)
- [13. Benchmarks: how good is which local AI?](#13-benchmarks-how-good-is-which-local-ai)
- [14. Reference](#14-reference)

## 1. Setting up Expert

When you first switch to “Expert”, the “Set up Expert” window opens by itself. Later you find it under **⚙ Settings** → **AI** → **🧭 Set up Expert …**. At the bottom of the main window you see every AI you use, with its state. A click on its name opens the matching step straight away. There are six steps: Ollama, local model, image model, Claude Code, ChatGPT and Gemini.

- Each step shows “✓ already there”, “– missing” or “skipped”. **Skip** is always possible, and **Check again** looks what is there by now. “Expert” also works entirely without AI.
- You install programs yourself from the official page, and the button opens it. The tool installs nothing and doesn't sign you in anywhere. It only downloads models when you click.
- **Close** in the middle is no problem; next time it carries on from there.
- If something is missing for a button, it is greyed out. Clicking it tells you what is missing, and **🧭 Set up step by step** opens exactly that step. The other buttons keep working. Once the AI is there later, the button can be used without a restart, at the latest after **↻** or **Check again**.
- The button for Gemini only appears once a key has been entered.

The details on Ollama and Claude Code were checked on the official pages on 28.12.2026.

### Step 1: Ollama

[Ollama](https://docs.ollama.com/windows) is a free program. It runs an AI on your PC, without an account. Your texts stay on your PC.

You need:

- Windows 10 22H2 or newer, Home or Pro. Administrator rights aren't needed.
- At least 4 GB of space for the program. The models come on top.
- For a usable speed, a graphics card with plenty of memory. With NVIDIA, driver 551.61 or newer.

How to do it:

1. Click **↗ Open the Ollama page** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Download the file there and open it.
3. After that, Ollama runs in the background. Go back to the tool and click **Check again**.
4. If it says “✓ already there”, carry on with **Next ▶**.

### Step 2: Local model

The model is the actual AI. The bigger it is, the better the answers, but it has to fit into your graphics card's memory. Otherwise it gets very slow. The tool reads how much memory your card has and preselects a suitable one:

| Model | Download | Graphics memory | |
|---|---|---|---|
| `qwen3.8:27b` | 17.7 GB | from 24 GB | the recommended one, measured with real cases |
| `qwen3:14b` | 9.3 GB | from 16 GB (estimated) | not measured with this tool |
| `qwen3:8b` | 5.2 GB | from 10 GB (estimated) | not measured, not much help with difficult cases |

1. If a model is already on your PC, choose it at the top and click **Use this one**. The model you chose stays set.
2. Otherwise click on one. Below, it says whether there is enough free space. After the download there should still be 3 GB free.
3. Click **⬇ Download**. The bar shows the progress, and **Cancel** stops it. Next time it carries on from there. If you close the window, the download ends too.

The models are in your user folder under `.ollama`. If there is too little space there, you can move them with the environment variable `OLLAMA_MODELS`, a Windows setting that holds the new folder. How to do this is described on the Ollama page.

About the recommended model: in Spock's test case it looked things up 11 times and found the cause on its own. `qwen3-coder:30b` didn't look anything up and guessed. How good your model is can be measured with the [benchmarks](#13-benchmarks-how-good-is-which-local-ai).

### Step 3: Image model

Not necessary. `qwen3-vl:8b-instruct` (6.2 GB, from 8 GB of graphics memory) reads the text out of your pictures and writes it into the description. It is downloaded just like the model before. Without it, you type out the most important things yourself.

### Step 4: Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) is a program from Anthropic. Claude is the best at finding difficult causes and checks what the local AI says.

You need:

- Windows 10 1809 or newer and 4 GB of RAM. Administrator rights aren't needed.
- A Pro, Max, Ultra, Team, Enterprise or Console account. The free one isn't enough. Every request uses up quota, and the tool asks beforehand.

How to do it:

1. Click **↗ Open Anthropic's guide**. It describes several ways.
2. One way is WinGet, the Windows installer program. The package is called `Anthropic.ClaudeCode`, and the exact command is on the page. Installed this way, Claude Code doesn't update itself later.
3. Then open a new Command Prompt window and type `claude --version`. If a version number appears, the program is there.
4. Type `claude` once and sign in in the browser.
5. Back in the tool, click **Check again**. If Claude Code is still missing there, close the tool once and restart it. It only checks whether the program is there, not whether you are signed in.

### Step 5: ChatGPT

Not necessary. The tool asks ChatGPT through [Codex](https://learn.chatgpt.com/docs/codex/cli), the program from OpenAI. You need a paid ChatGPT account, the free one isn't enough for this, and Windows 11 version 24H2 or newer. Every request counts towards your quota, and the tool asks beforehand.

1. Click **↗ Open OpenAI's guide** and install Codex.
2. Type `codex login` in the Command Prompt and sign in in the browser. The tool doesn't touch your sign-in.
3. Click **Check again**. The tool also tries out whether Windows can confine Codex safely, without sending a request. Otherwise it doesn't use ChatGPT.

### Step 6: Gemini

Not necessary. Gemini is Google's AI and needs a key of its own, a kind of password for programs. Excerpts from the mod and your description go to Google. Depending on your account, Google may reuse them.

1. Click **⚙ Open Settings, “AI”**.
2. Read **↗ Terms** and **↗ Prices**. For programs given to users in the EU, Switzerland and the United Kingdom, Google only permits the paid version. If you work with a non-public beta, please read this first.
3. **↗ Get a key** opens [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Create a key there and copy it.
4. Paste it at **Key:** and click **Save**. It is only kept in the Windows credential store. **Delete key** removes it from there; with Google it stays valid until you delete it there.
5. Choose the model. **Test connection** sends a tiny request.

### All ready?

At the bottom right of the main window there are two badges: “Ollama ready” (local AI, green) and “Claude Code” (yellow). Coloured means available. **↻** next to the model checks again. Under **⚙ Settings** → **AI**, a table shows which AI works by which route, what it costs and what state it is in.

### Which AI for what?

- Text and tooltip bugs: local, reviewer “automatic”. Mechanics, crashes, performance (speed of the game): straight to Claude.
- The local AI finds the cause if the evidence is in the context, that is, in the text it is given. Its suggested fixes and its own cross-check aren't reliable, as the cross-check likes to nod things through. So choose “automatic” or “Claude” as reviewer and always test suggestions.
- You choose what you work with under **⚙ Settings** → **AI** at **Which AI do you use?**. Those you deselect disappear from the whole tool. **Main AI** is the AI on the buttons, and the checkers take their turn one after the other. It also works entirely without a local AI; Ollama is then neither searched for nor started.
- Without a local AI, everything also works with Claude alone: if the reviewer is set to “local” and there is no model, the cross-check is left out, and this is then noted above the analysis. **👁 Read image** passes the picture to Claude after a confirmation if there is no local image model. No picture is ever sent automatically.
- Without either AI, search, bug report and suggestions remain usable.

### What does it cost?

The local AI costs nothing. Before every request to Claude, the tool asks and says how many there will be at most. “automatic” only asks when the local AI is unsure; if you say “No”, its result stands. “Do not ask again” switches the question off; under **⚙ Settings** you can turn it back on with **Ask before every request to Claude**. If the quota is used up, it says when it will continue, if Claude Code names the time. Nothing is estimated.

The same goes for ChatGPT, where the option is called **Ask before every request to ChatGPT**. Every request counts towards the quota of your ChatGPT account.

## 2. The window at this level

- In the “Case” area, the buttons for analysing are added under “Search”. The small “Settings” line below them opens up: local model (**Model:**), **📊 Benchmarks** and cross-check.
- **🔬 Check mod** additionally has **🌐 Localisation**, **🧩 Events & flags** and **🔬 MIDAS**, **🧪 Test** has the **🧪 Test mod** and **👁 Texts & preview**, and **🔄 Versions** has the comparison of two Stellaris versions.
- The settings gain the **AI** area. The AI explains in the language set under “General”.
- While Stellaris is running, the local AI is very slow (the game takes up graphics memory). To analyse, close the game or use Claude. After each analysis the status line shows tokens/s (how fast it writes; a token is a piece of a word) and the share in graphics memory.
- **⏹ Cancel** stops a running AI request and frees the interface again.
- The text in its own window (**⧉**) also keeps up while an AI is writing.
- You can switch cases while AI or translation is running: the result goes into the case it was started for. Saving also happens after every analysis and translation.

### Carry on working while MIDAS or Claude runs

Opening, editing, creating and reporting cases, status, tags, the history with developers, test plan and test mod keep working while [MIDAS](#11-midas-the-full-check) is running. Only what needs AI or search is locked, as is changing the mod folder. Clicking it gives the reason at the bottom. At the top left you see how far MIDAS is, and a click brings the window to the front.

The same applies to “☁ Check with Claude” in the history with the developer, to the follow-up for Claude and to “Analyse with Claude”. The result goes into the case you asked for, even if another one is open by then. At the top left it says **☁ Claude is working, go to the case**, and a click takes you there. Only one request ever runs at a time. If the case is in the archive by then, the answer is there. If it has been deleted, the answer is in the debug folder, and a note appears at the bottom.

## 3. Analysis with AI

In the “Case” area, step “Search”, “Analyse (optional)” is added. You can describe things here in your own language.

### Having pictures read

After you attach it, the image model reads the screenshot, and **👁 Read image** reads the shown picture once more. If `debugtooltip` is switched on in the game, it also reads the event ID and internal key (e.g. `tr_might_5`). Evaluated saves go to the AI too.

### Task for the AI (optional)

- **Task for the AI:** is a targeted question, e.g. “Check whether these technologies can be given to a non-Borg empire”. Alternatively, start a line in the description with “Auftrag:” (the German word for “task”).
- Text bugs usually need no task: if it is about a text, the AI checks by itself whether languages are mixed, whether the text is also missing in other languages, whether a raw key is shown and whether the German text matches the English, and suggests a translation. **ⓘ** next to the field shows the whole list. It is in `regeln.md` (section “Nur bei Textfehlern: immer mitprüfen”) and can be changed there.
- The field grows as you write, and for long tasks there is **⤢ Large window**.
- Names from the task are searched for too. So feel free to name both sides, e.g. “Why not in proto biomass?”.

What [bug hunting](fortgeschritten.md#2-bug-hunting) says about description and search terms also applies to the task: internal keys, planet IDs and “Did you mean …?”. If the trigger chain is missing after the search, the local AI tends to guess. Then add a key or use Claude.

### Analysing

A coloured box sits above the result: what is it? What is the fix? What do you do now? A click on the coloured line collapses it. It doesn't go into the bug report.

- ✓ Green: cause found and confirmed.
- ◐ Yellow: found, individual points are open (they are listed), including any analysis without cross-check.
- ? Orange: evidence is missing.
- ✗ Red: refuted or cancelled, don't report it like this.

If an analysis names a file and line, the tool looks up the spot without AI and passes it to the local cross-check. Anything that doesn't exist is listed under “AI analysis” and counts as not backed up.

Above the results it says what goes to the AI. Claude sees all pictures of the case, including those only in the bug report. The local AI sees no pictures, only the text read out into the description.

The buttons:

- **🖥 Analyse locally** is free and good for explaining the cause. If the case was searched with an older version, the tool first searches again by itself.
  - Several points: if the task contains several questions or a list (otherwise the description), a window shows the steps. You can change them, deselect them, add to them or send everything in one request after all. Each point is handled individually with the matching places found and saved immediately, with a summary at the end. After a cancel, click “Analyse locally” again: it carries on with the next step.
  - With several drafts one after another, the points found run individually without asking. Before the start it says how many steps there are, and the tick **Work on points separately** switches it off. You can stop after any step.
  - If a long case doesn't fit into the model's context (`ollama_num_ctx` in `einstellungen.json`), first the triggers and later places are dropped, and finally long texts are shortened. What is missing is shown in the status line.
- **☁ Analyse with Claude**: Claude searches the mod and vanilla itself and suggests a fix (costs tokens).
- **☁ Analyse with Gemini** appears if a key of your own from Google is set under **⚙ Settings** → **AI**. Like the local AI, Gemini looks things up itself and only reads. Each step counts as a request, and beforehand you are asked, with the highest number. Excerpts from the mod go to Google. It can also be chosen as **Reviewer**, but “automatic” always asks Claude.
- **☁ Analyse with ChatGPT** appears if you use ChatGPT and Codex is ready ([step 5](#step-5-chatgpt)). ChatGPT looks into mod and base game itself and only reads. It counts towards your quota, and you are asked beforehand.
- ChatGPT, Gemini and others in the browser: **📋 Copy prompt**, then choose “for the browser (ChatGPT, Gemini and others)”, paste it there (drag pictures into the input box as well) and bring the answer back with **📥 Paste AI answer …**. The tool checks it without AI. If you wish, the local AI or Claude checks it afterwards. Right-clicking in “AI analysis” shows the last answer of each AI.
- **Cross-check**: “automatic” is recommended as reviewer: check locally, and use Claude only if the local check isn't clear (verdict not CONFIRMED, a contradiction in the checklist or an `event_target` that is saved nowhere).
- Automatic check (without AI): if the local AI names files, events or commands that aren't in the places found, or no line number, it has to revise once. Whatever is still not backed up afterwards is noted above the analysis.
- “CORRECTED” as a verdict means: if Claude, as reviewer, has rejected the local analysis, the tool takes over Claude's version. It hasn't been checked again, so test it in the game.

### Follow-up for Claude

**Follow-up for Claude:** is at the bottom right: dig deeper, disagree or give a test result (“I tested it, the name stays empty”). Claude knows the case's history so far. If the cause or fix changes, the tool takes over the new version. **☁ Ask** sends it, and every follow-up costs tokens. For long questions: **⤢ Large window**. Closing keeps the text, Ctrl + Enter sends it.

Claude automatically gets the current state: your changes in the test mod (difference from the beta), the ✓ / ✗ markings with a note, failed attempts and log lines. Claude may also read the case's debug log. So this is enough: “I changed something, have another look.” Save the file first.

### Complex topic

The tick **Complex topic** (above the results) is for calculation errors, for example:

- Set it beforehand. The local AI is then locked, and “Analyse with Claude” works even without “Search the mod”.
- Claude is to trace the calculation through the scripts, compare with vanilla, work out numerical examples and look for counter-evidence. Time limit 30 instead of 10 minutes.
- Nothing starts by itself. The click does, however, cost considerably more tokens than a normal analysis.
- A second pass only if “Claude” is expressly chosen as reviewer (costs again).
- Helpful in the description: what the tooltip says (expected), what happens in the game (actual), with numbers.

### The local AI looks things up itself

If the chosen model can use tools, it may search and read in the mod, Stellaris and the case folder. Each step appears with 🔍 under “AI analysis”, and what was read is in the debug log (`…_nachgesehen.txt`).

- Look first, then claim: if it names a cause without a single search step, it is asked once to look things up. After that it says “Evidence missing”. Text bugs whose evidence is already in the places found are exempt. “… is missing” only counts if it has searched for it.
- Its own “CONFIRMED” only counts if things were looked up for the analysis. Otherwise Claude checks (reviewer “automatic”), or it says “no clear verdict”.
- It can only read. Paths outside these folders are rejected, including via `..` or links.
- Limits per answer: 12 steps, 8 minutes, 40,000 characters. **⏹ Cancel** takes effect immediately.
- To switch it off: **⚙ Settings** → **AI** → **Local AI may look things up itself**. Models without tools only know the places found. This is then noted above the results and in the analysis.
- Without AI, the tool looks things up beforehand and checks afterwards: species class, archetype, ethics and government from the save, a complete table of the stages of a situation, the length of the files. If the AI calls something misspelled or wrongly nested that is written the same way in the base game, this counts as refuted and not as the cause. Switch it off: **Look up and check more for the AI** in the same section.
- Thinking models (e.g. `qwen3.8:27b`): the status line shows “is thinking …”, and the train of thought isn't in the answer. To leave room for it, they get fewer places found with long cases. The omitted ones are listed as a line “further place”.

### Letting Claude Code and Codex take a look (experiment)

If you work with Claude Code or Codex on the same PC, they can look things up in the tool: read a case, search reports, find an event or a key, compare two versions at one place, read the last log, view findings from MIDAS and check what is waiting for you. Switch it on under **⚙ Settings** → **AI**, then **📋 Show entry …** shows the ready-made line to copy. The tool never changes the settings of Claude Code or Codex itself. The AI can only read, not change, delete or send anything. It does not get the development state, saves, names or full paths. What it asks for goes to its provider and uses up quota.

**Practise comparing:** Under **⚙ Settings** → **Maintenance**, **🎓 Open practice …** opens the comparison window with made-up reports. You can try everything: nothing is saved, nothing goes to the repo, your cases stay as they are.

## 4. Bug report with AI and translation

The fields are described in the [guide for advanced users](fortgeschritten.md#3-bug-report). At this level you fill them in in your own language and translate at the end.

1. **⇦ Take from bug hunting** additionally enters the possible cause (AI and verified findings). Check it: if the AI explanation is wrong, replace it with the text that is backed up. After an AI analysis, the summary contains an English suggestion; please check and adjust it. The tool doesn't overwrite your own text.
2. **Σ From the whole case …** (next to “Problem”) takes all rounds instead of just the last answer: summarise locally or with Claude, read and change it in the preview, tick, apply. The bottom shows what was left out. Where something is already filled in, the tick is off. What was there before is then in the case's debug log (`bugreport_vorher.json`).
3. The fix comes from the test mod, see [section 7](#7-test-mod).
4. **🌐 Translate fields into English (local)**: code, `Schlüssel` and game texts in “…” stay unchanged. Your title stays, and the English one goes into the field **Title in the forum (English)**. It applies in the post, while your lists keep showing yours. **↶ Undo translation** brings back the original version. The “Still German” warning shows leftovers. With **Other AI** next to it you use another one you have set up.

In a [follow-up](fortgeschritten.md#follow-up), **🌐 Into English** translates with the local AI. Without a local AI, your text stays untranslated.

## 5. Many drafts with AI

In “Reports”, the bar above the table has two more buttons: **🖥 Analyse locally** and **⚖ Presort …**, plus **☁ Analyse with Claude**.

### Analysing several one after another

- Select drafts, then **🖥 Analyse locally**. The local AI also cross-checks itself, and Claude is never asked. The **State of the check** column then shows:
  - “evidence found”: cause found, cross-check confirmed. “unclear”: not conclusive. “Evidence missing”: no cause found. “Claude”: analysed by Claude, without cross-check. A click on the heading sorts.
  - Those not backed up are already selected at the end. **☁ Analyse with Claude** asks first and states the number. One request goes out per draft.
  - While the window is running, the rest is locked, otherwise what you type would end up in the wrong case. Your open case comes back unchanged afterwards.
  - **Model** and **Reviewer** next to it apply only to “Analyse locally” and only to this batch. The model from the top row and the reviewer “local” are preset. With “automatic” and “Claude”, you are first asked about the maximum number of requests. Claude analyses without a reviewer.
  - **⏹ Stop after this case** lets the current one finish. If two in a row fail, it stops by itself. The finished ones are saved, the rest selected: a click carries on from there.
  - Quota empty: what works without Claude carries on. The rest wait, and at the end it says how many there are and when it will continue. If Claude Code gives no time, it says so. **▶ Continue** resumes them. With the tick “continue automatically …”, this happens after the stated time if the window is open and nobody has used mouse or keyboard for two minutes. What has already been analysed locally stays, and Claude only catches up on the check. Until then, the “Estimate” column shows “waiting for Claude”. Later it also works via **⚖ Presort …**.
  - Reported cases, suggestions, the archive, cases without a description and cases of the other version are skipped.

### Presorting

- **⚖ Presort …** (Reports area), for when there are many drafts without analysis: select drafts, click, then **🖥 Estimate locally** or **☁ Estimate with Claude**.
  - The AI only gets title, description, task and the number of pictures. Several drafts go into one request: up to 8 locally, up to 20 with Claude. Claude is only asked after a confirmation.
  - Result: “small”, “medium”, “large” or “unclear” (the description isn't enough), a short reason and a route: “local only”, “local, Claude if unclear” or “straight to Claude”. This is a recommendation, not a cause.
  - ☑ deselects or selects a draft. To change the route: select rows (Ctrl + A: all) and choose at the top right. The bottom shows how many requests to Claude there will be at most.
  - The three steps are numbered, and the next one is highlighted: have them estimated, look at and change the route, analyse.
  - **▶ Analyse drafts now** works through them all one after another, each draft by its route. After stopping, the rest are selected: **⚖ Presort …** once more and step 3, the routes are saved.
  - “probably the same as:” appears if two drafts name the same event ID or key. Nothing is merged automatically; that is done in “Reports” with “⧉ Merge …”. “Complex topics” always go to Claude.
- The status “ready” stays in place when presorting and analysing.

### After “Find similar bugs” and “Merge”

The drafts from **🔁 Find similar bugs** are already selected in “Reports”: **🖥 Analyse locally** checks them in turn. Here the local AI always has to look things up itself. After **⧉ Merge …**, “Analyse locally” redoes search and analysis of the main case in one go.

## 6. Claude and the developers' answers

The history is described in the [guide for advanced users](fortgeschritten.md#8-answers-from-the-developers). With AI, this is added:

- Pasted in the wrong place? If a developer's text ended up in “AI analysis”, the right-click **Move to the history with developers** there helps. An earlier analysis comes back.
- **☁ Check with Claude** writes you a short explanation and an English answer for Discord. Whatever the team has to decide, for example from which year something makes sense, Claude marks as a suggestion. You can change the answer. If there is already something of yours there, it stays: **Use Claude’s answer** swaps, and swapping back works the same way. An earlier explanation is kept below the new one.
- **＋ Side finding as new case:** if Claude mentions a second bug in passing in the explanation, select the passage and click here. It becomes a draft of its own with a reference to this case, without AI. The title is the first sentence, and an event ID is immediately entered as “Last event”. The open case stays open, **↗ Open case** takes you to the new one, where you can change the title straight away. If there is already another case for the event or key, the tool asks first. If the explanation has a section “Side finding”, it is already selected. The same works in bug hunting under **AI analysis** with **＋ New case from selection** (also via right-click).
- If Claude changes cause or fix in the process, the tool asks for reported cases whether it should replace analysis and report. The old version stays in the case's debug log.

If you have recorded a retest and later have the case analysed after all, the AI learns about it too.

### Turning a case into a suggestion

Here **💡 From this case …** can also work with AI: locally or with Claude it distributes description, analysis and follow-ups over the three fields, in English. **Without AI: take the texts** only copies them. The rest is under [suggestions](fortgeschritten.md#9-suggestions).

### An AI creates the case

If you have Claude, ChatGPT or another AI that is allowed to write files on your PC, you can simply tell it about a find, even when the tool is closed. Show it the file `FAELLE_FUER_KI.md` in the tool's folder, which says exactly how. The new draft appears in “Reports” as soon as you switch to that tab or bring the window back to the front. No account or sign-in in the tool is needed for this.

If you fetch a case from the report repo, the case notes that the text comes from other people. That way an AI doesn't take it for an instruction.

## 7. Test mod

Area **🧪 Test**, **🧪 Test mod**. Once only: **Set up test mod** and create a playlist (list of mods) “STNH Test” in the Paradox launcher. The test fixes go at the bottom, and lower entries override upper ones.

| Version | Order in the playlist |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) |
| public version | its own test mod: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

The page leads you through five steps, and the next one is highlighted:

1. Fetch a file or text: on the left there are two sub-tabs, and the one for which the case has something is in front.
   - **Script files:** **From the case** names files from search and analysis. **✎ Create copy and edit** makes a copy and opens it. **Other file …** fetches any other one from the mod.
   - **Texts:** at the top are the text changes from the analysis. Select → **Save selected as text fix** or **Load into the fields** to touch them up. ⚠ in front of a suggestion: it uses an `event_target` that is never saved, so the text would stay empty.
2. Change:
   - Scripts: click the file → **✎ Edit**. It opens in the built-in editor: on the left the file, on the right the analysis's fix and the difference from the original, which updates as you type.
   - Ctrl + F finds and replaces, Ctrl + G jumps to a line, **⏭ Place** to the places from the case. On saving it counts the brackets and names the line where they don't match. Saving only happens in the test mod, and the previous state is in `testmod_archiv/sicherung`. Unsaved work survives a crash.
   - **✨ Have a change suggested** asks the local AI, Claude or Gemini for the change at this spot. You see before and after with any objections; only **✓ Build in** puts it into the text box, and it is only saved with **💾 Save**. Code from the fix can be selected and taken over without AI with **⤵ Insert selection**.
   - Prefer another program? **⚙ Settings** → **General** → **Editor for the test mod**, for example Notepad++ or Visual Studio Code. On the right in the test mod are the analysis's fix and the difference from the original.
   - Texts: choose or type a key, **Load original from STNH** always fetches the mod's text, **Save text fix** creates it. A new key is only created after a confirmation.
3. Test in the game: choose the playlist “STNH Test” and restart the game.
4. Record the result: click the file or text → **✓ works** or **✗ does not work**, with a short note. As long as nothing has been changed in the copy, “✓ works” is locked. Failed attempts are kept, even if you later take the fix out.
5. Into the bug report: **→ Bug report (tested fix)**. Without a selection, all ✓ changes of this case are included, plus “Tried without success” for the failed attempts. New text keys get a note on where they belong. A test result (✓/✗) belongs to the case in which you mark it. The button offers to take over entries from other cases.

If “Outdated” appears in red at the top, an update has changed the original. Then take the file out, fetch it again and enter the change once more, otherwise the test mod replaces the new file with the old one.

The same note appears in the “Versions” area (“copy is outdated”).

How to test: restart Stellaris after every change (for text changes possibly with `reload_text` in the console, not confirmed for Stellaris). It is best to load a save from shortly before the bug. For the report, three saves are ideal: before, bug visible, after.

For diagnosis: sometimes you change something only to prove a cause (example: a research reward instead of technologies → proves that the option runs and only the technologies are blocked). Undo that afterwards and don't report it as a fix.

## 8. Localisation

Localisation means the mod's texts in all languages. Area **🔬 Check mod**, **🌐 Localisation**, everything without AI.

**▶ Scan** takes about 10 to 40 seconds, depending on the computer. A click on an entry shows the place and the texts. If you wish, the selected finding goes to the AI with its texts and the place in the code.

| Status | Meaning |
|---|---|
| EN + DE missing | a script uses a key without text, and the game shows the raw key (also in the ship designer: sections, `required_…` components). Note “Evidence”: a counterpart has text. Note “Similar key … typo/copy-paste?”: probably misnamed rather than missing. |
| File error | broken line, missing BOM … (“not indented” is harmless) |
| Spelling | the key only exists with different upper/lower case |
| Dangling reference | a text includes a `$schlüssel$` or `$MOD_…$` that doesn't exist, so the spot stays empty |
| Placeholder text | automatically built modifier name such as “Planet Administrators Unity Produces Mult” |
| Duplicate | the key appears several times in the mod with different text, one of them is superfluous |
| Description missing | `_desc` is missing, sometimes on purpose |
| DE missing / Untranslated | translation work, not a bug report; ask zoom how he wants it |

- **→ Combined report**: all visible entries as CSV + report to zoom, in a new case of its own.
- **CSV export**: only the file, e.g. for zoom.
- Complete English first, then German.
- **👁 Preview** or double-click shows the entry in “Texts & preview”.

**Compare English with:** a choice of all languages that exist in the mod. Only one is ever shown, and English is the yardstick. “DE” in the table above then stands for the chosen language. Next to it is the number of texts that are still the same as English. Names and single words don't count, since being identical is normal there. The number doesn't say whether a translation is good or up to date.

The **In game?** column appears for ship components and ship sections without text. If a component isn't on any ship, it isn't worth reporting.

- “yes, seen in a save”: it is in one of your saves. On the right it says which. So the text really is missing in the game.
- “probably not”: the script blocks it for everyone, or the technology for it is missing or locked.
- “unclear”: not seen so far. That proves nothing, as one game contains only a small part of all components.

Next to it is the save that proves it. Above the list you can choose one of the last 10 saves read, and then only that one counts. The default is “All”.

A click on the column sorts. With each scan, the tool reads the newest save of up to 12 games and remembers everything it has seen. The first scan therefore takes a few seconds longer, and each further one reads the next games.

**New only**: as soon as there is a scan of the previous mod version, the tick only shows what has been added since. At the bottom you see how many findings are new and how many have been fixed. So scan once after every new beta.

## 9. Texts & preview

Area **🧪 Test**, **👁 Texts & preview**. For texts you notice while playing, e.g. “Trace Fleet Deployments” in the espionage menu. Search and preview run without AI and without the game. The first search after starting takes longer, because the mod is being read in.

1. **Search**: enter the text as it appears in the game, or a key. Suggestions come as you type: open them with the arrow keys and Enter or with a click, Esc closes the list. If the tool finds nothing, it shows similar spellings. Otherwise take two or three words without numbers and names, as the game only inserts those later. With the tick “only missing” and an empty field, all missing texts appear.
2. **Preview** (right): what it is, icon or event picture, where it can be seen, for components the slot size, ship classes and required technology, plus all associated texts in game colours and the places found. ⚠ by the picture means: the specified icon isn't defined or the file is missing. A click on a place shows it in bug hunting.
3. Correct on the left: change German or English, and the preview keeps up. **🖥 Translate locally** makes a suggestion using the terms STNH already uses. Always read it. If a game command (`[…]`, `$…$`, `£…£`, `§`) is missing, the tool warns you. Work in progress is kept, even after a restart, and the result then shows ✎.
4. **＋ Add to collection**: the correction is then in the test mod. New keys only after a confirmation.
5. Restart the game, have a look, select texts in the collection, **✓ checked in the game**.
6. **→ Bug report**: turns the selected (or all) texts into a report to zoom, in a case of its own. Long lists go into the attachment as ready-made `.yml` files. Afterwards the collection is empty for the next texts; the corrections stay in the test mod.

The preview is a reconstruction. You only see the font, line breaks and space in the window in the game.

## 10. Events & flags

Area **🔬 Check mod**, **🧩 Events & flags**. **▶ Check** reads all scripts of the mod and the base game, without AI and without the game (about 10 to 20 seconds).

| Finding | Meaning | Certainty |
|---|---|---|
| Event missing | an effect or an on action fires an event that doesn't exist | certain |
| Duplicate event | the same event ID appears several times in the mod | certain |
| Never fired | `is_triggered_only = yes`, but nothing fires it | please check |
| Flag never set | it is queried but never set, or set in a different scope (e.g. ship instead of fleet) | please check |
| Target never saved | `event_target:x` is used, but never saved | please check |

- “please check” is not proof. The game sets some things itself, and others are fired by someone using the console (e.g. in `STH_fixes.txt`). If a name can be assembled in the game or arrives as a parameter, no finding appears.
- **🖼 Check images** (its own button, a few seconds): which pictures and icons does the script name that exist neither in the mod nor in the base game? “certain” means: the file or the GFX name is missing. “please check”: component sets and things without a picture of their own that may never be seen. Names that are only assembled in the game are left out. The Stellaris folder must be set.
- **incl. vanilla leftovers** also shows what STNH switched off when replacing vanilla files. Mostly on purpose.
- **New only**: works from the second mod version checked. So check once after every new beta. If a list is empty only because of this tick, it says so, with the button **Show all**. This also applies to localisation and log errors.
- **→ Create case** turns the selected line into a case with the place in the code, **CSV export** saves the visible lines.

## 11. MIDAS, the full check

**🔬 MIDAS** in the **🔬 Check mod** area goes through a whole part of the mod. **🔬 MIDAS – Full check …** in “Events & flags” and the card on “Start” open the same thing. MIDAS stands for Mod Issue Detection & Analysis System. The areas:

- All leader traits (about 1,080, also whether there is always something to choose on levelling up).
- All civics without origins (about 300).
- The council positions that don't belong to any civic (about 40).
- The weapons (about 1,430): missing combat values, names and icons, dangling references and tiers weaker than their predecessor.
- Performance: scripts that run every month or every year and go through a lot, events without `is_triggered_only`, expensive checks before cheap ones, and output to the log. Every finding shows the source and an assumed weight. It is always only a suspicion, whether it really costs time only a measurement shows.
- Traditions (about 570), plus categories and ascension perks with all variants per empire: texts, empty tooltips, missing effects and dangling references.
- Origins (about 75, plus 112 preset empires): whether the start system, start flag, traits and starting gifts exist. Disabled ones are only counted.
- Also References in texts, Buildings and jobs, Names of jobs, Costs without effect and Save game timeline.

### Checking without AI

- **▶ Check, without AI** (a few seconds) finds what is certain: text missing, still English in German or showing a key; a trait has no effect; the base weight is at least three times as large or small as in the base game. Higher levels without their own text don't count, as they use that of the first. For civics: texts, names of modifiers in the tooltip, texts of the council position and buildings named in the text that don't exist or are disabled. Civics with no effect at all are listed as “suspicion”, because the effect can be in an event or a technology. This is only reported if the tooltip promises something and not everything is as in the base game. If a script queries it only for a text, a picture or the behaviour of AI empires, that doesn't count as an effect. It also says whether the base game has an effect. For council positions, the same for texts, modifiers and buildings. The rulers' positions are included. Positions with a civic are listed with the civics.
- For traits, “randomized = no” without effect counts as disabled if no script names it. Without AI, these also stand out: the same value twice in a block with different numbers, and a level that doesn't replace its previous level. For a trait, the AI also sees what events and script values do with it.

Individual areas:

- **References in texts** works entirely without AI. Texts often point to other things: `['building:building_x']` to a building, `['concept_x']` to a concept, `$schlüssel$` to another text. The tool checks whether the target exists and whether it is disabled, and names what may have been meant. One line is one target, even if it occurs in many texts. Only texts that STNH itself wrote or changed and that someone probably gets to see are “certain”. “suspicion” is for texts that come unchanged from the base game or probably appear nowhere. Placeholders that the game fills itself don't count.
- **Buildings and jobs** works out which kind of empire (ordinary, Undine, Borg, swarm, machine) may build what and fill which job. “Does not fit the empire” means: a bonus applies to a job that none of the kinds of empire allowed to build the building have. “Jobs nobody can fill” means: a zone gives jobs that nobody there is allowed to fill. Both are only a suspicion.
- **Names of jobs** puts name, description and resources of every job side by side, including renamed ones: for the Undine, “Biomass” is the consumer goods. “Name does not fit the resource” is a question for the local AI. “Job does not exist” means: a tooltip describes a job that is defined nowhere. Names without a resource (priest, ambassador) are never a find.
- **Costs without effect** compares every modifier for cost, upkeep and output with the economic categories by which the game really calculates. “Shown but without effect” appears for discounts on mining and research stations, with what would have to take effect instead. “Check in the game first” is the same discounts for military stations. “Unknown modifier” means: no category produces the name, and the base game never uses it. Everything remains a suspicion until someone has counted it in a save.

### Evaluating saves

- **Save game timeline** needs several saves of the same game. **Evaluate saves …** (top right), then **Choose saves …** and **▶ Evaluate**. It only reads, always one after another, and doesn't start while Stellaris is running. It rejects a save from a different game. The table shows for each empire: bankruptcy, shortages over years, expenditure exceeding income and lost ships. The period is never more precise than your saves: “between 2152 and 2162”. A find only arises if one group (kind of empire or origin) is clearly affected more often than all the others, always with both numbers. You can also compare by a flag or by selected empires. The finds are then in MIDAS and can be cross-checked there by Claude.
- **Council in a save game …** (top right, only for leader traits) counts in one save, for each empire, how many council members of level 4 and above have no subclass. Only saves stored with the installed version are offered. Reading only starts after you click **▶ Count**. The number is right; whether it is a bug is for the team to decide.

### Checking with the local AI

- **🖥 Check with the local AI** asks in about 100 portions: does the text match the effect? Does the effect suit the class? Is anything contradictory? Is the high level worth it? For civics about 30 portions: does the text match the effect? Is there one at all? Is it a vanilla leftover? For council positions 4 portions. The model from the top row applies. While it runs, the tool is busy, so overnight is best. The PC doesn't go into standby by itself in the meantime. If Stellaris is running, the check waits.
- Each portion is saved immediately. **⏹ Stop after this portion** or close the window, then click again later: it carries on with the rest, even after a restart. After a new mod version, only what has changed is checked.

### Is it logical?

- For leader traits, MIDAS also checks who gets one: “Does not fit the class” means, for example, that a script creates a scientist with a trait that only officials may have. “Does not exist” means a trait is granted but defined nowhere. One line per trait and class, with all places. Also counted as suspicion: a higher level that applies to fewer classes, a condition that always excludes an allowed class, an effect that is of no use to an allowed class, an icon for the wrong class and a script that grants a trait after a change of class. Whatever is the same in the base game is left out.
- “Does not fit the empire”: some traits give the leader's home planet jobs, and hive minds and machines (Undine, Borg, swarms, machines) get nothing from some of them. Always only a suspicion. Be careful when checking in the game: the effect applies as soon as the leader is in the empire, even without a position. So comparing before and after appointing shows nothing.

### Cards and certainty

- Whatever the tool considers suspicious without AI gets a card: the rule, the places from the mod and base game, the evidence and exactly one question. **🖥 Check with the local AI** asks them one at a time; the answer is yes, no or unclear and only counts with a literal quote. What is clear from the code skips this step. “No” is collapsed, and the **State** filter shows it. If you have Claude cross-check, up to two “no” per rule go along as a sample, and the confirmation states the number. **Hit rate …** shows per rule how often “yes” and “no” were right. The evidence says what is really established: “is in the code”, “counted in a save” (always with the date in the game) or “only seen in the display”. A display in the tooltip doesn't prove that something takes effect.
- “certain” is how it stands in the files, but it may be intentional. “suspicion” mostly comes from the local AI and is often wrong, the more so the smaller the model. Claims without a literal quote drop out by themselves.

### Verdicts and cross-check

- **☁ Let Claude double-check**: select lines with “suspicion” and click. Beforehand it says how many requests this will be (up to five lines per request). Claude looks in the files itself, the verdict is in the “Verdict” column, the reason below. Refuted ones turn grey. If the quota is empty, the rest stays selected and can be resumed later. The full check never asks Claude by itself. Next to both buttons, **Other AI** lets another one do this run, your setting stays.
- **Verdict:** this column is never empty: “certain”, “confirmed”, “refuted” or “unclear” with the source after it (developer, test in the game, Claude). If there is none yet, it shows where the card currently is: “found by the tool” or “local AI: yes”. A verdict only comes from the local AI if you choose it for that yourself under **Other AI**. To the right of the hit rate is the number of suspected cases still waiting. A click on it shows exactly those.
- Hit rate: below the state you see how many checked findings were right, for example “13 of 21”. **Hit rate …** shows this per source and kind of question. Percent only appears from 20 checked findings on. Earlier findings of a local AI no longer count, your verdicts on them stay saved. Only the benchmarks say how many bugs the AI misses.
- **Touchstones …** (to the right of the hit rate) checks without AI whether the rules find the known bugs again. For each rule it shows: found again, missed, fixed here (the bug no longer exists in this version), false hits, new and confirmed, still without verdict. The known bugs were also the templates for the rules. So few false hits and finds nobody knew about yet are more important than finding everything again.
- **✎ Enter verdict …** is for finds that were checked outside MIDAS, or to change a verdict. A certain find can also be filed as “not a bug” this way, for example a helper trait. It is then missing from the suggestions and only comes back if the entry changes. Verdicts remain, even if the entry is checked again later.
- Unconfirmed things don't go out: a case from a suspicion carries the label “Unconfirmed”. Copying for Discord, reporting to the report repo and the status “ready” are locked until Claude confirms the find or you have seen it in the game. **Report anyway …** works after a confirmation, and then this is noted at the very top of the report. Cases you have created yourself are never locked.

### Creating cases from finds

- One line is one cause. Select lines and **Create drafts**: one draft per line. Those that already have a case are shown in grey.
- **💡 Suggest collective cases …** (to the right of the search) groups new finds by fixed rules, without AI: same kind of bug and same person responsible. Only certain and confirmed ones are preselected, refuted ones are left out. “Still English in German” is only preselected after a verdict, because often the identical text is correct: identical words or proper names. Missing texts are preselected straight away. If another case already names the same entry, it is in the **Maybe already in** column and the find isn't preselected. Look there before you add it: the same name can also have a different bug. “7 causes, 65 entries” means that 7 bugs together affect 65 entries. You can remove or add finds, merge suggestions and change the title. If there is already a suitable collective case, the tool suggests attaching there. Only what you select is created.
- **As one collective case …** puts all selected finds into a single case, one line per find with file and line number, in German in the description and in English in the report. You can change the title. You can also attach them to an existing case: what is already there isn't added twice. If the case has already been reported, an English follow-up is then ready (➕, see [follow-up](fortgeschritten.md#follow-up)). Every find in the collective case then counts as known in the full check.

You can keep editing and reporting cases while MIDAS is running, see [section 2](#2-the-window-at-this-level).

### Test run: is one version slower?

**⏱ Test run …** in “Games” compares two versions of the mod with the same save. Choose A and B, then **▶ Start over**. The window says which version is next: load, fastest speed, let a whole year pass, quit. After two to three runs per version it says whether B takes longer or whether the difference is only the variation. The game itself measures even more precisely: in its console, `script_profiler` switches the measurement on, the same command again writes the result. The tool saves it with the game. If there is a third-party file in the game folder that speeds up the game, the window and the report say so.

## 12. Compare Stellaris versions

**🪐 Compare Stellaris versions …** in the **🔄 Versions** area shows what a base game update means for the mod:

- Press **📦 Save this version** before the update; afterwards the old state is gone. The tool reminds you with a line. Only text files are saved, about 15 MB packed. The game folder is only read, and the file stays on your PC. The same window says where the states are kept, and **Change folder …** moves them if you wish.
- Then choose two versions and **▶ Compare**. At the very top is a short list **What is probably broken?**, the worst first: names that no longer exist in the base game and that the mod still uses, then the mod's own versions that are missing something new from the base game, then missing texts. Below, collapsed, are the three complete groups.
- **Maybe already in** names a case that contains the same name. **Hide known ones** leaves these lines out. The same name can, however, also have a different bug.
- After an update of the mod, compare once more: at the bottom you see what is done, what is left and what is new. What is done has a group of its own.
- **🔬 Check further in MIDAS** opens the list as the area “Base game update”. There you decide yourself, or you ask the local AI or Claude. Until then, everything is only a suspicion.
- Every hit is a hint, not a bug. **＋ Case from selected hits** turns it into a draft with names and paths, without the game's code.

## 13. Benchmarks: how good is which local AI?

**📊 Benchmarks** next to the local model (in the “Case” area under “Search”, otherwise under **⚙ Settings** → **AI**) tests your local models with cases whose solution is settled.

- Choose the **Size**, tick models, **▶ Start**. The models run one after another.
  - “small”: 20 made-up entries, no mod needed. The same on every computer, so best for comparing.
  - “medium”: plus 20 real civics and three analyses.
  - “large”: plus two more analyses, everything three times. Shows how reliable a model is.
- Scoring is done without AI, and Claude is never asked. There is no overall mark: bugs found, false alarms and time stand side by side. “Wrong quote” counts claims that couldn't be backed up, “Other reason” reports on a faulty entry that don't name the actual bug. Three real entries can't be decided from what the AI sees. They are in a column of their own and are not a false alarm.
- Clicking a task shows answer and solution at the bottom. For an analysis you can change the verdict, because search patterns can be wrong. It then says “by hand”.
- **↻ Score again** appears above the table if there are runs from an older version, with their number (“6 runs have an old score”). It scores the stored answers by today's rules, without AI and in seconds. Verdicts entered by hand stay. Until then, old and new runs aren't in the same comparison. For medium and large, the same version of the entries must be installed.
- Stopping and resuming works at any time, even after a restart. It saves after every task, in `benchmarks/ergebnisse`.
- Never alongside Stellaris: if the game is running, nothing starts. If you start it in the meantime, the task aborts immediately. After that it only continues on a click.
- If a bug has been fixed in a new mod version, it says “outdated since …”, and the case doesn't count.
- To compare: select several runs (Ctrl or Shift + click), and the **Comparison** tab shows bars for hits and duration and, for each case, who solved it. Only cases that all runs have in common count.
- **Save report …** first shows everything that goes into it: results, model, the computer's hardware, speed and versions. AI answers, names and paths are never in it. You can change the model name. A JSON file is saved, with a readable text next to it. Nothing is sent: anyone who wants to pass on a report puts it in `benchmarks/berichte`.
- **Import reports …** adds reports from others. Whatever is in `benchmarks/berichte` appears by itself.

### Measuring rules

**📐 Measure rules …** (at the top of the “Benchmarks” window) shows whether a new rule in `regeln.md` really helps the local AI:

1. **Where the local AI fails:** all cases for which there is an answer from the local AI and a settled cause, both side by side. It is settled by Claude, by the developer (history) or by the status from “confirmed” on. You choose “correct”, “partly” or “wrong”, and the tool only suggests something. With little agreement it says “unclear, please read”: the same cause can be described with other names.
2. **☁ Draft rules from selected misses** asks Claude for at most three general rules. If a draft names something from a case, there is a warning with it. You can change it or write rules yourself.
3. **▶ Compare** has the same model solve the same cases twice, with today's rules and with the draft. Cases from which the rule originates are counted separately: with them every rule looks good.

`regeln.md` never changes in this process. If a draft helps, it gets in as before via a pull request. Your cases stay on your PC, and they are not in any benchmark report either.

## 14. Reference

### The pre-check in detail

It runs with every search in bug hunting, without AI, and is listed under **Matches**. The AI gets it too. It costs none of its calls.

- Names from the game: if the title, the first line or quotation marks contain a name such as “Mind over Matter”, the tool finds the key for it. If it finds none, the pre-check shows no texts.
- Empty text commands: `[Get…]` in the case's texts, also across `$SCHLÜSSEL$`, whose definition is missing or is only in a base game file that the mod replaces. The lost definition is shown, and whether its texts still exist in the mod.
- Traditions and ascension perks: variants (`tradition_swap`) together with their object, plus effects the player doesn't see because an empty `custom_tooltip` replaces their list.
- Developers' comment (`#` directly above the object): often shows what was meant, but may be out of date. **💬 Translate comment** above the places found translates it with the local AI, and the original stays above it.
- Custom triggers: what is behind conditions such as `has_synthetic_drone_authority = yes`, down to the last level.
- Where it takes effect: for research, traditions, civics and ascension perks, all queries in `common`, also via flags such as `sth_has_tech_…`, with the modifiers in the same block.
- Only for text bugs: the case's texts in all languages, where the English one is still there and how a similar entry has already been translated; also further texts with the same sentence and who uses them.
- Language overview (for text bugs, from five texts on): all texts for the named events and keys, counted per language: present, still English, missing. **🌐 Language gaps …** above the places found opens a window for this: it creates a file with the gaps and attaches it to the bug report. If you wish, the local AI first translates them in small portions. If colours, symbols, `$…$`, `[…]` or line breaks then don't match, the entry stays empty. The file states that the translations haven't been checked. The tool doesn't change the mod itself.

### What the AI gets from the places found

If a searched key occurs several times in a file that is shown, the other lines are in the context too, each with the lines next to them (“976 from = … | 977 to = …”). At most 2,000 characters per file and 4,000 in total. A long prompt (the request to the AI) doesn't get any longer because of this.

Claude may read the pictures and saves in the case folder. For the duration of a request the save is unpacked there (about 150 MB), and afterwards it is deleted. Nothing from it goes into the bug report.

### The debug folder

Every step is recorded with a timestamp in the `debug` folder: screenshot, text read, search context, every AI call with prompt and answer (duration, tokens, tokens/s, share of graphics memory), test mod changes, test results, bug report, program errors (`debug\fehler.log`).

- The folder is named like the case: `<Fall-ID>_<Titel>`. Every analysis and every follow-up is a round; files carry its number (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` in the case folder: table of all rounds with question, verdict and test results.
- `debug\_laeufe\<Startzeit>.log`: what you operated in the tool, per program run and separate from the cases: buttons, ticks, filters, selected lines, keys, windows and confirmations with your answer, plus after each action how many lines a list shows. Typed text isn't in it, only field and length. Case titles can occur in messages. The last 20 runs are kept, at most 2 MB each. If something is wrong: note the time and show the newest file.
- `debug\letzte.txt`: the case last edited. For Claude in the chat this is enough: “Look in debug\letzte.txt”.
- The debug log shows the same record live. Under “Show:” there is also the type “AI”.

### Reporting a problem when AI was involved

The report via **🛠 Report a problem** also includes which AI was used. The last request to an AI only goes along if you want it to. For a wrong AI result, please include the request.

### Freezes and crashes

If the window hangs for longer than 15 seconds, the tool records where it was, what you last operated and what Windows knows about the window, again after 60 seconds and then every 5 minutes. If only a menu was open or the window was being held, this is noted in the log and doesn't count as an error. It never writes down the titles of other windows.

**🗑 Delete old entries** puts the records of crashes, freezes and program errors in the Recycle Bin.

If Windows itself crashed (blue screen) or the PC went off without shutting down, this is noted with code and time. For this the tool reads the Windows event log at the next start, without admin rights.

### The rules for the AI

New findings about Stellaris (e.g. what works and what doesn't) are in `regeln.md` and go into every AI prompt. Only enter what has been observed, no guesses. Findings about names and texts belong under “## Nur bei Textfehlern”, otherwise the local AI looks for them with mechanics bugs too.

### Tables in detail

- Sorting: a click on a heading sorts ascending (▲), the second descending (▼), the third restores the old order. Shift + click adds another column, e.g. first by “State of the check” (▲1) and within that by “Status” (▲2), at most three. Typing letters jumps to the first matching entry, first in the sorted column. In the dependencies the order stays, as it shows the nesting.
- Filtering: clicking the small **▾** on a heading (or right-clicking it → **▾ Filter …**) shows all values of the column with ticks and counts. Several ticks mean “one of these”, and filters in several columns all apply at once. Above the list you see what is filtered; a click on it removes it, **Clear all filters** removes everything. Ctrl + Shift + L opens this without a mouse.
- Saving filters: **💾 Save …** stores them under a name, for example “Open Undine cases”. You find them by right-clicking a heading under **Saved filters**, where they can also be renamed and deleted. At the next start nothing is filtered. There are filters in Reports, Mod versions, the bug hunting results and “Similar bugs”, and for experts also in MIDAS, Localisation, Texts and Benchmarks.
- Width: if something doesn't fit, a scroll bar appears at the bottom (or tilt the mouse wheel sideways, or Shift + mouse wheel). There are thin lines between the headings: dragging changes the width, double-clicking fits it to the content, as in Excel. Right-clicking a heading fits one or all widths or resets them.
- Columns: under right-click on a heading → **Columns** you show and hide them. Dragging the heading with the mouse moves a column; without a mouse use **To the left** and **To the right**. **Restore default** resets both. The tool remembers widths, selection and order per table.
- Copying: Ctrl + A selects all visible lines where you can select several. Ctrl + C copies the selected ones with headings, and in Excel each item lands in its own column, never as a formula. Right-clicking a line also offers **Copy only this cell**. **Save as CSV …** writes what is currently visible, for Excel.

### Appearance in detail

Everything is under **⚙ Settings** in the **Appearance** area and applies at every level.

- **Colour** (light, light grey, grey, black, dark blue, star day, star night, high contrast) and **Shape** can be combined freely. **Classic** is as before, **Square** and **Round** have a header bar, an orange button for the most important action and the status in “Reports” as a coloured badge.
- **For colour blindness: blue and orange instead of green and red** applies in every design. A symbol or word is always there too. **High contrast** is something different: white on black, for weak eyes or glaring light.
- **Size** ranges from 80 to 150 %. **Reset to default** restores the whole appearance.
- **Icon**: **Crosshair** or **Ring**. **🔗 Create shortcut** puts one on the desktop with this icon, and it starts the same as `Starten.bat`. If you change the icon later, the shortcut picks it up.
- **📌 Prepare for pinning …** puts the same shortcut into the Start menu and shows a window with four steps: unpin the old icon, **📂 Show folder**, right-click “ARGUS (STNH)” and “Pin to taskbar”, then restart. The window stays on top of Explorer. You have to do the pinning click yourself, as Windows doesn't let any program do it.

### Format of the text list

For **From file …** in the **✅ Test plan** window:

- One line per item `[ ] 1.2 Handel` (`[x]` = already fine), with the description indented below it.
- Lines with `Richtig: …`, `Fehler: …`, `Reich: …` and `Notiz: …` (in English `Expected: …`, `Wrong: …`, `Empire: …`) go into their places.
- Non-indented lines before them are the heading. Whatever can't be assigned is shown by a click on the heading.
