"""Captain Pip's Gradio view. Start with python app.py --ui --mock."""
from base64 import b64encode
import json
import re
import time
from html import escape
from pathlib import Path
import gradio as gr

ASSETS = Path(__file__).parent / "assets"
PORTRAIT = (ASSETS / "captain.svg").read_text(encoding="utf-8")
# Load once so changing expression does not resend the image.
photo = b64encode((ASSETS / "pip-silver.png").read_bytes()).decode()
sky = b64encode((ASSETS / "harbor.svg").read_bytes()).decode()
CSS = (ASSETS / "pip.css").read_text(encoding="utf-8").replace("PIP_IMAGE", photo).replace("HARBOR", sky)

# Rehearsal examples only. Quotes must still pass the real source validator.
SAMPLES = {
    "When will my bags arrive?": (
        "Most bags arrive between 3:00 p.m. and 6:30 p.m. Look just outside your cabin door.",
        ("Most guests receive their bags between 3:00 p.m. and 6:30 p.m.", "Bags are left outside the cabin door.")),
    "Where can I eat before 11:30 a.m.?": (
        "The Beanline Coffee Bar sells pastries for $3 before 11:30 a.m.",
        "If you are hungry before 11:30 a.m., the Beanline Coffee Bar is the only venue serving food, and it sells pastries for 3 dollars."),
    "What can I wear to dinner in the Grand Salon?": (
        "Evening dress is relaxed. Please skip shorts, swimwear and flip-flops in the Grand Salon. For smart evenings, choose a collared shirt or a dress.",
        ('The dress code in the evening is relaxed.', 'Shorts, swimwear, and flip-flops are not worn in the Grand Salon at dinner.', 'Twice during each week we have a "smart evening", which means collared shirts or dresses.')),
}
TRAP = "Is there a singles welcome reception?"


def rehearsal(messages):
    """Use a prepared example only when the quote is in the retrieved text."""
    context, _, question = messages[-1]["content"].rpartition("\n\nQUESTION: ")
    time.sleep(1.25)  # Make the reading state visible in offline demos only.
    answer, quote = SAMPLES.get(question, ("", ""))
    parts = re.split(r"(?m)^\[(S\d+)\] ", context)
    for sid, section in zip(parts[1::2], parts[2::2]):
        quotes = quote if isinstance(quote, tuple) else (quote,)
        if quote and all(q in section for q in quotes):
            return json.dumps(dict(answerable=True, answer=answer,
                                   citations=[dict(section_id=sid, quote=q) for q in quotes], not_covered=""))
    reason = ("I couldn’t find a singles welcome reception in the selected sections."
              if question == TRAP else "No offline example matched this question and its selected passages.")
    return json.dumps(dict(answerable=False, answer="", citations=[], not_covered=reason))


def captain(state, status):
    return f"""<div class="captain {state}">
    <div class="intro"><small>MS LoveByte</small><strong>Welcome aboard!</strong>I’m Captain Pip. Ask me about your first hours aboard.</div>
    {PORTRAIT}<div role="status" class="status">{status}</div></div>"""


def answer_card(question, result, selection, path, source, offline):
    title = "Offline example" if offline else "Captain Pip"
    html = f'<div class="result" role="status"><div class="kicker">{title}</div><h2>{escape(question)}</h2>'
    if result["answerable"]:
        html += escape(result["answer"])
        for c in result["citations"]:
            html += (f'<div class="quote">“{escape(c["quote"])}”<br>'
                     f'<small>Guest guide · {escape(c["section_id"])}</small></div>')
    else:
        html += escape(result["not_covered"])
        if offline and question not in SAMPLES and question != TRAP:
            html += " Try one of the buttons below."
        else:
            html += " Please ask Guest Services."
    html += f'<details><summary>View source context · {escape(selection.method)}</summary>'
    html += f'<small>{escape(Path(source).name)}</small>'
    for s in selection.sections:
        html += f'<div class="source">[{escape(s.id)}] {escape(s.title)}\n{escape(s.text)}</div>'
    if not selection.sections:
        html += "<br>No matching sections. No model call was made."
    return html + f'</details><small>Saved to output/{escape(Path(path).name)}</small></div>'


# Rigid jaw plate follows the original smile contour. Speech gates the servo cycle.
PORTRAIT = PORTRAIT.split('<g transform="translate(551')[0] + """
<defs><clipPath id="pip-jaw-mask"><path d="M458 608 C490 622 601 599 648 568 L679 630 657 699 Q633 728 539 736 Q506 738 489 713 L443 655Z"/></clipPath></defs>
<g class="mechanism">
<path fill="#28141b" d="M458 608 C490 622 601 599 648 568 L659 620 Q578 689 467 655Z"/>
<path fill="#fff3d9" d="M473 612 Q557 612 636 575 L628 593 Q547 627 487 625Z"/>
<path fill="#9c4645" d="M500 650Q540 614 628 621L626 654Z"/>
<g class="jaw"><image width="1218" height="1292" clip-path="url(#pip-jaw-mask)"/></g>
</g></svg>"""
CSS += """
.captain .mechanism{visibility:hidden}
@media (prefers-reduced-motion:no-preference) {
 .captain.pip-speaking .mechanism{visibility:visible}
 .captain.pip-speaking .jaw{animation:pipTalk 1.08s linear infinite}
 .captain.pip-speaking .signals{animation:light .7s ease-in-out infinite;filter:drop-shadow(0 0 11px #43ffff)}
}
@keyframes pipTalk {
 0%,24%,50%,82%,100% {transform:translate(0,0)}
 8%,15%,59%,68% {transform:translate(9px,44px)}
 32%,41%,89%,94% {transform:translate(5px,23px)}
}
@media(min-width:700px) {
  .captain {height:264px}
  .captain svg {right:2%}
}
"""

# The browser handles speech. The Python pipeline still validates each answer.
VOICE = r"""() => {
  function connect() {
    const play = document.getElementById("play");
    const test = document.getElementById("voice-test");
    const output = document.getElementById("pip-answer");
    if (!play || !test || !output || !document.querySelector("#music-level") || !document.querySelector("#theme-picker") || !document.querySelector("#voice-state")) {
      setTimeout(connect, 200);
      return;
    }
    if (play.dataset.voiceAttached) return;
    play.dataset.voiceAttached = "yes";
    const synth = window.speechSynthesis;
    const status = text => document.querySelector("#voice-state").textContent = text;
    let active = false, previous = "", serial = 0;
    // Keep this flag outside Gradio's replaceable portrait element.
    let isTalking = false;
    function talking(flag) {
      if (isTalking !== flag) { isTalking = flag; adjustMix(); }
      const face = document.querySelector(".captain");
      const svg = face?.querySelector("svg");
      const image = svg?.querySelector(".jaw image");
      if (image && !image.hasAttribute("href")) {
        const url = getComputedStyle(svg).backgroundImage;
        image.setAttribute("href", url.slice(4,-1).replace(/^["']|["']$/g, ""));
      }
      face?.classList.toggle("pip-speaking", flag);
    }
    const portraitBox = document.querySelector(".captain").parentElement;
    new MutationObserver(() => talking(isTalking)).observe(portraitBox, {childList:true, subtree:true});
    let music, greeting, track, fading;
    const level = document.getElementById("music-level");
    function adjustMix() {
      if (!track || !music || music.state === "closed" || fading) return;
      const target = Number(level.value) / 100 * (isTalking ? .28 : 1);
      track.gain.setTargetAtTime(target, music.currentTime, isTalking ? .08 : .35);
    }
    level.oninput = adjustMix;
    function finishMusic() {
      if (!track || !music || music.state === "closed" || fading) return;
      const ctx = music;
      fading = true;
      track.gain.setTargetAtTime(0, ctx.currentTime, .48);
      setTimeout(() => { if (ctx.state !== "closed") ctx.close(); }, 2600);
    }
    // The chosen file stays inside the browser. No Gradio upload or remote URL.
    let recording = null;
    const picker = document.createElement("input");
    picker.type = "file";
    picker.accept = "audio/*";
    picker.hidden = true;
    document.getElementById("theme-picker").after(picker);
    picker.onchange = () => {
      recording = picker.files[0] || null;
      document.getElementById("theme-title").textContent = recording ? recording.name : "Original jingle";
    };
    document.getElementById("theme-picker").onclick = () => picker.click();
    function openingMusic() {
      const Context = window.AudioContext || window.webkitAudioContext;
      if (!Context) return;
      const ctx = music = new Context();
      ctx.resume().catch(() => {});
      if (recording) {
        recording.arrayBuffer().then(bytes => ctx.decodeAudioData(bytes)).then(buffer => {
          if (ctx !== music || ctx.state === "closed") return;
          const source = ctx.createBufferSource();
          source.buffer = buffer;
          // Preserve the original sound and loop short recordings until the final line.
          source.loop = true;
          track = ctx.createGain();
          track.gain.value = 0;
          source.connect(track);
          track.connect(ctx.destination);
          adjustMix();
          source.start();
        }).catch(() => {
          if (ctx === music && ctx.state !== "closed") {
            document.getElementById("theme-title").textContent = "Cannot play this file. Try MP3 or WAV.";
            ctx.close();
          }
        });
        return;
      }
      const start = ctx.currentTime + 0.045;
      const mix = ctx.createGain();
      mix.connect(ctx.destination);
      mix.gain.setValueAtTime(.42, start);
      mix.gain.linearRampToValueAtTime(.13, start + 1.65);
      mix.gain.setValueAtTime(.13, start + 3.5);
      mix.gain.linearRampToValueAtTime(0, start + 4.9);
      function note(key, offset, length, volume, type) {
        const osc = ctx.createOscillator(), envelope = ctx.createGain();
        const t = start + offset;
        osc.type = type;
        osc.frequency.value = 440 * 2 ** ((key - 69) / 12);
        envelope.gain.setValueAtTime(0, t);
        envelope.gain.linearRampToValueAtTime(volume, t + .035);
        envelope.gain.exponentialRampToValueAtTime(.0001, t + length);
        osc.connect(envelope); envelope.connect(mix);
        osc.start(t); osc.stop(t + length + .01);
      }
      // Original short electric-piano fanfare with a soft synth bass.
      [[50,57,61,66],[47,54,57,62],[43,54,59,62],[45,52,59,61],[50,57,61,66]].forEach((chord,i) => {
        chord.forEach((key,j) => note(key, i*.84 + j*.025, 1.5, .15, "sine"));
        note(chord[0]-12, i*.84, .82, .2, "triangle");
      });
      [69,73,76,78,76,73,71,74,78,81,76,73,74].forEach((key,i) => {
        const t = [0,.21,.42,.84,1.26,1.47,1.68,1.89,2.1,2.52,2.94,3.15,3.36][i];
        note(key,t,i===12?1.5:.64,.2,"triangle");
        note(key+12,t,.35,.055,"sine");
      });
      setTimeout(() => {if (ctx.state !== "closed") ctx.close();}, 5300);
    }
    function stopVoice() {
      talking(false);
      if (music && music.state !== "closed") music.close();
      track = null; fading = false; music = null;
      clearTimeout(greeting);
      serial++;
      active = false;
      if (synth) synth.cancel();
      status("Voice off");
    }
    function speak(text, finalLine = false) {
      if (!synth || !window.SpeechSynthesisUtterance) {
        if (finalLine) finishMusic();
        status("Speech unavailable. Try Chrome or Safari.");
        return;
      }
      const voices = synth.getVoices().filter(v => /^en/i.test(v.lang) && v.localService);
      const preferred = voices.find(v => /Daniel|Oliver|Alex$|Arthur|Aaron|Gordon/i.test(v.name)) || voices[0];
      if (!preferred) {
        if (finalLine) finishMusic();
        status("No local English voice found. Try Test voice again or switch browsers.");
        return;
      }
      const id = serial;
      const line = new SpeechSynthesisUtterance(text);
      line.voice = preferred;
      line.lang = preferred.lang;
      line.rate = 1.0;
      line.pitch = 0.88;
      line.onstart = () => { if (id === serial) { talking(true); status("Speaking · " + preferred.name); } };
      line.onend = () => { if (id === serial) { talking(false); if (finalLine) finishMusic(); status(active ? "Demo voice on" : "Voice finished"); } };
      line.onerror = () => { if (id === serial) { talking(false); if (finalLine) finishMusic(); status("Voice unavailable. Try a different browser."); } };
      status("Starting voice…");
      synth.speak(line);
    }
    if (synth) synth.getVoices();
    test.addEventListener("click", () => {
      stopVoice();
      speak("Welcome aboard. I’m Captain Pip, your cruise concierge.");
    });
    play.addEventListener("click", () => {
      stopVoice();
      try { openingMusic(); } catch (_) { /* Voice still works without Web Audio. */ }
      active = true;
      previous = output.querySelector("h2")?.textContent || "";
      greeting = setTimeout(() => speak("Welcome aboard the M S Love Byte, where the Wi-Fi is strong and the chemistry is stronger."), 1500);
    });
    document.getElementById("stop").addEventListener("click", stopVoice);
    document.getElementById("voice-off").addEventListener("click", stopVoice);
    window.addEventListener("pagehide", stopVoice);
    new MutationObserver(() => {
      if (!active) return;
      const card = output.querySelector(".result");
      if (card?.getAttribute("role") === "alert") { active = false; finishMusic(); return; }
      if (!card) { previous = ""; return; }
      const question = card.querySelector("h2")?.textContent;
      if (!question || previous === question) return;
      previous = question;
      const copy = card.cloneNode(true);
      copy.querySelectorAll(".kicker,h2,.quote,details,small").forEach(n => n.remove());
      const finalLine = question === "Is there a singles welcome reception?";
      if (finalLine) active = false;
      speak(question + " ... " + copy.textContent.trim(), finalLine);
    }).observe(output, {childList:true, subtree:true, characterData:true});
  }
  connect();
}"""

def launch(args, pipeline, llm, friendly_error):
    offline = args.mock and not args.demo_error

    # A generator can send two updates to Gradio for one question.
    def ask(question):
        question = (question or "").strip()
        if not question:
            yield captain("unsure", "Ready to help"), '<div class="result">Type a question or choose one below.</div>'
            return
        yield captain("busy", "Checking guide…"), ""
        try:
            result, selection, path = pipeline(args.source, question, args.mode, args.k,
                llm=rehearsal if offline else llm, log=lambda *_: None)
            card = answer_card(question, result, selection, path, args.source, offline)
            if result["answerable"]:
                yield captain("ready", "Answer below"), card
            else:
                yield captain("unsure", "Let me explain"), card
        except Exception as exc:
            label = friendly_error(exc).split("]")[0].lstrip("[")
            yield captain("unsure", "Please try again"), (
                f'<div class="result" role="alert">I couldn’t check the guide. '
                f'Please try again or ask Guest Services.<br><small>{escape(label)}</small></div>')

    # Both modes reuse ask(). Only the source of the model response changes.
    tour_questions = (list(SAMPLES)[0], list(SAMPLES)[2], TRAP)

    def tour():
        yield captain("welcome", "Captain Pip"), "", "", "Welcome aboard the MS LoveByte, where the Wi-Fi is strong and the chemistry is stronger."
        time.sleep(8)
        for number, text in enumerate(tour_questions, 1):
            progress = f"Question {number} of 3"
            for face, card in ask(text):
                yield face, card, text, progress
            if 'role="alert"' in card:
                yield face, card, text, "Demo paused after an error. Check the message below."
                return
            if number < 3:
                time.sleep(10 if number == 1 else 13)
        yield face, card, text, "Demo complete · Try your own question"

    with gr.Blocks(title="Captain Pip | MS LoveByte", analytics_enabled=False) as page:
        badge = "Offline demo" if offline else "Boarding day"
        gr.HTML(f'<div id="mast"><div><b>LoveByte <i>Cruises</i></b><em>Romance, rebooted.</em></div><span>{badge}</span></div>')
        hero = gr.HTML(captain("welcome", "Ready to help"))
        with gr.Row():
            question = gr.Textbox(label="Your question", show_label=False, container=False,
                                  placeholder="Type your question…", lines=1, max_lines=3, scale=4, elem_id="ask")
            send = gr.Button("Ask Pip", min_width=126, elem_id="send")
        with gr.Row():
            play = gr.Button("▶︎  Play demo" if offline else "▶︎  Live demo · 3 questions, up to 6 calls", elem_id="play")
            stop = gr.Button("Stop demo", elem_id="stop", min_width=112)
        gr.HTML('<div class="foot"><button type="button" id="voice-test">Test voice</button> · '
                '<button type="button" id="voice-off">Mute</button> · '
                '<span id="voice-state" role="status">Full track · Ready</span></div>')
        gr.HTML('<div class="foot"><button type="button" id="theme-picker" style="color:#76ffeb;text-decoration:underline">Choose local theme</button> · <span id="theme-title" style="color:white">Original jingle</span></div>')
        gr.HTML('<label class="foot" style="color:white">Theme volume <input id="music-level" type="range" min="0" max="60" value="28" style="vertical-align:middle;accent-color:#76ffeb"></label>')
        progress = gr.HTML(elem_id="tour-note")
        answer = gr.HTML(elem_id="pip-answer")
        tour_event = play.click(tour, outputs=[hero, answer, question, progress],
                                concurrency_id="pip", concurrency_limit=1,
                                show_progress="hidden", api_name=False)
        stop.click(lambda: (captain("welcome", "Ready to help"), "", "", "Demo stopped"),
                   outputs=[hero, answer, question, progress], cancels=[tour_event],
                   queue=False, show_progress="hidden")
        events = dict(outputs=[hero, answer], show_progress="hidden", concurrency_id="pip",
                      concurrency_limit=1)
        gr.on(triggers=[send.click, question.submit], fn=ask, inputs=question, **events)
        gr.HTML('<div class="heading">Popular questions</div>')
        for example in SAMPLES:
            button = gr.Button(example, elem_classes=["quick"])
            button.click(ask, inputs=gr.State(example), **events)
        note = "Captain Pip · Your cruise concierge<br>LoveByte Cruises · Fictional guest guide"
        if offline:
            note += "<br>Prepared examples only. No AI call. Try the buttons or type “" + TRAP + "”"
        gr.HTML(f'<div class="foot">{note}</div>')
    page.launch(js=VOICE, css=CSS+"\n#voice-test,#voice-off{cursor:pointer;color:#76ffeb!important;text-decoration:underline;padding:4px;font-size:16px} #voice-state{color:white}", theme=gr.themes.Soft(font=["Arial","sans-serif"]), footer_links=[])
