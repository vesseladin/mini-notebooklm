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
        "Most guests receive their bags between 3:00 p.m. and 6:30 p.m. Bags are left outside the cabin door."),
    "Where can I eat before 11:30 a.m.?": (
        "The Beanline Coffee Bar sells pastries for $3 before 11:30 a.m.",
        "If you are hungry before 11:30 a.m., the Beanline Coffee Bar is the only venue serving food, and it sells pastries for 3 dollars."),
    "What can I wear to dinner in the Grand Salon?": (
        "Evening dress is relaxed. Please skip shorts, swimwear and flip-flops in the Grand Salon. For smart evenings, choose a collared shirt or a dress.",
        'The dress code in the evening is relaxed. Shorts, swimwear, and flip-flops are not worn in the Grand Salon at dinner. Twice during each week we have a "smart evening", which means collared shirts or dresses.'),
}
TRAP = "Is there a singles welcome reception?"


def rehearsal(messages):
    """Use a prepared example only when the quote is in the retrieved text."""
    context, _, question = messages[-1]["content"].rpartition("\n\nQUESTION: ")
    time.sleep(1.25)  # Make the reading state visible in offline demos only.
    answer, quote = SAMPLES.get(question, ("", ""))
    parts = re.split(r"(?m)^\[(S\d+)\] ", context)
    for sid, section in zip(parts[1::2], parts[2::2]):
        if quote and quote in section:
            return json.dumps(dict(answerable=True, answer=answer,
                                   citations=[dict(section_id=sid, quote=quote)], not_covered=""))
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
        time.sleep(5)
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
            play = gr.Button("▶︎  Play demo" if offline else "▶︎  Live demo · up to 3 API calls", elem_id="play")
            stop = gr.Button("Stop demo", elem_id="stop", min_width=112)
        progress = gr.HTML(elem_id="tour-note")
        answer = gr.HTML()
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
    page.launch(css=CSS, theme=gr.themes.Soft(font=["Arial","sans-serif"]), footer_links=[])
