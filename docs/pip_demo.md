# LoveByte Cruises • Romance, rebooted.

## Rehearsal

Use Python 3.12 and Gradio 6.33.0. Run `python app.py --ui --mock`. Play demo uses three prepared examples, real retrieval and quote validation. For live answers configure OPENAI_API_KEY and run `python app.py --ui`. Live demo can use three billable calls. Stop demo cancels playback but a request already sent may finish. Set browser zoom so the answer and quote are visible. The animation is silent. Alex reads the welcome.

## Four minutes, no slides

**0:00–0:25 • Alex** Start on the welcome screen. “You’ve just boarded a singles cruise. Your suitcase is somewhere on the ship, you have dinner plans and you’re wondering whether there’s a welcome reception. Meet Captain Pip.” Say whether you are showing prepared examples or live answers.

**0:25–1:05 • Alex** Click Play demo. Read “Welcome aboard the MS LoveByte, where the Wi-Fi is strong and the chemistry is stronger.” Let the questions appear. Give the audience time to read each card. Point out the bag delivery window and the dinner dress code. When the reception question appears, pause. “It sounds plausible. But does the guide say it’s happening?” In live mode describe the actual response.

**1:05–2:10 • Vessela** Expand View source context. Show the filename and selected passages. Explain how one fictional guide is cleaned and split into sections, how keyword retrieval selects up to five sections above 24,000 characters, and why that saves prompt space. Point out that a missed passage is possible.

**2:10–3:10 • Alex and Vessela** Click the luggage shortcut. Read one quote and find it in the expanded context. Explain that Python checks quoted words against the cited section. It cannot prove the whole answer is accurate. Show the saved Markdown or JSON. In live mode, invite one variation if there is time.

**3:10–3:50 • Alex** “I designed Pip for first-time passengers who want a quick answer. One tap saves typing. The lights show when Pip is checking. The quote lets the passenger check too.” Explain that the next test is to compare paraphrases from the 18-question file and check whether passengers can recognize unsupported answers.

**3:50–4:00 • Alex** “Pip can help you find dinner. The chemistry is up to you.”
