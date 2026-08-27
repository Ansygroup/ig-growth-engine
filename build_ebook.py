#!/usr/bin/env python3
# Build "The Arab Manager's Leadership Playbook" - ENGLISH-ONLY e-book PDF
import os
_FDIR = os.environ.get("WINDIR", "C:\\Windows") + "\\Fonts"
FONT = os.path.join(_FDIR, "arial.ttf")
FONT_B = os.path.join(_FDIR, "arialbd.ttf")

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("Arabic", FONT))
pdfmetrics.registerFont(TTFont("Arabic-Bold", FONT_B))

OUT = r"C:\Users\ansy0\The_Arab_Manager_Leadership_Playbook.pdf"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

NAVY = colors.HexColor("#0B2545")
GOLD = colors.HexColor("#C9A227")
GREY = colors.HexColor("#4A4A4A")
LIGHT = colors.HexColor("#F2F4F7")

styles = getSampleStyleSheet()
def S(name, **kw):
    base = dict(fontName="Arabic", fontSize=11, leading=16, textColor=GREY)
    base.update(kw)
    return ParagraphStyle(name, **base)

title_st = S("title", fontName="Arabic-Bold", fontSize=26, leading=30, textColor=NAVY, alignment=TA_CENTER)
sub_st   = S("sub", fontSize=13, leading=18, textColor=GOLD, alignment=TA_CENTER)
h2_st    = S("h2", fontName="Arabic-Bold", fontSize=15, leading=20, textColor=NAVY, spaceBefore=10, spaceAfter=4)
body_st  = S("body", alignment=0, spaceAfter=6)
quote_st = S("quote", fontName="Arabic-Bold", fontSize=12, leading=18, textColor=GOLD, alignment=TA_CENTER, spaceBefore=6, spaceAfter=6)

from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak)

story = []

# COVER
story += [
    Spacer(1, 3*cm),
    Paragraph("THE ARAB MANAGER'S", title_st),
    Paragraph("LEADERSHIP PLAYBOOK", title_st),
    Spacer(1, 0.6*cm),
    Paragraph("30 principles to build presence, earn respect, and lead with impact", sub_st),
    Spacer(1, 1.5*cm),
    Paragraph("By @ahmedbinnurhussein", S("by", fontSize=12, alignment=TA_CENTER, textColor=GREY)),
    Paragraph("Price: $19", S("price", fontName="Arabic-Bold", fontSize=14, alignment=TA_CENTER, textColor=GOLD)),
    PageBreak(),
]

# INTRO
story += [
    Paragraph("Why this playbook exists", h2_st),
    Paragraph("Most managers are promoted for what they know, not how they lead. Within 90 days the gap shows: "
              "people comply but don't commit. This playbook is the field manual I wish I had — 30 battle-tested "
              "principles you can apply this week, not someday.", body_st),
    Paragraph("Read one principle a day. Apply it. Then teach it to someone on your team. Leadership is a muscle; "
              "this book is your rep scheme.", body_st),
    PageBreak(),
]

principles = [
    ("1. Presence beats perfection","You don't need to be the smartest person in the room. You need to be the calmest. Calm reads as competence."),
    ("2. Decide in public, decide fast","Indecision costs more than a wrong call. Make the call, name the trade-off, move."),
    ("3. Praise in public, correct in private","Recognition is fuel; embarrassment is poison. The order matters more than the words."),
    ("4. Write it down","If it isn't written, it didn't happen. A one-line note prevents a one-hour meeting."),
    ("5. Ask before you tell","The best diagnosis starts with a question. 'What do you think?' surfaces the real problem."),
    ("6. Own the outcome, share the credit","When it works, point at the team. When it fails, point at the mirror. That's the whole job."),
    ("7. Be early","Early is on time. On time is late. Lateness is a silent message that your time matters more than theirs."),
    ("8. Listen to understand, not to reply","Most conflict is two monologues. Stop loading your response and actually hear them."),
    ("9. Set the standard, then live it","Your team watches your worst day, not your best speech. Consistency is the only real policy."),
    ("10. Say no clearly","A vague yes is a future fire. A clear no protects your yes. Respect beats comfort."),
    ("11. Delegate the task, keep the context","Don't dump work — transfer the why. A person who knows the why improvises better than you scripted."),
    ("12. Meetings need an agenda or they're optional","No agenda, no meeting. A 15-minute standup beats a 60-minute drift every time."),
    ("13. Hire for character, train for skill","Skills are teachable in months. Trust is not. Bet on who they are."),
    ("14. Feedback is a gift — unwrap it weekly","Don't wait for reviews. Ask 'what should I stop, start, keep?' every Friday."),
    ("15. Protect focus like cash","Every notification is a small withdrawal. Batch them. Deep work is where leadership is actually built."),
    ("16. Conflict avoided is conflict deferred","The hard conversation you skip today costs 10x next quarter. Name it kindly, now."),
    ("17. Show your work","Transparency builds trust faster than charisma. Let them see how you decide."),
    ("18. Rest is strategy","Burnt leaders make burnt decisions. A tired 'yes' is a risky 'yes'. Recover on purpose."),
    ("19. Metrics tell the story","If you can't measure it, you're guessing. Pick 3 numbers your team lives by."),
    ("20. Culture is what you tolerate","Your lowest accepted behavior is your real standard. Raise the floor, not the poster."),
    ("21. Be the calm in the storm","When everything breaks, your tone sets the temperature. Breathe. Then lead."),
    ("22. Teach what you know","The fastest way to master something is to teach it. Your team's growth is your leverage."),
    ("23. Admit what you don't know","Saying 'I don't know yet' buys more respect than a confident bluff. Curiosity scales."),
    ("24. Finish what you start","Half-done initiatives kill morale. One completed thing beats ten begun."),
    ("25. Respect the ladder you climbed","The people below you remember how you treated them on the way up. Reputation is compound interest."),
    ("26. Speak last in the room","Your title biases the room. Hear everyone, then add. You'll decide better and they'll own it."),
    ("27. Invest in one mentor, be one mentor","Up and down the chain. Guidance in, guidance out. That's how the craft survives."),
    ("28. Write the one-pager","If you can't explain it in one page, you don't understand it yet. Distill."),
    ("29. Celebrate small wins loudly","Momentum is made of small victories announced. Don't wait for the big one."),
    ("30. Lead like you'd want to be led","The oldest rule, the only one you can't fake. Start there, end there."),
]

for t, b in principles:
    story.append(Paragraph(t, h2_st))
    story.append(Paragraph(b, body_st))
    story.append(Spacer(1, 6))
story.append(PageBreak())

# CLOSING
story += [
    Paragraph("Your 30-day start", h2_st),
    Paragraph("Apply one principle per day. On day 30, pick the three that changed the most and make them your "
              "non-negotiables. Then teach this playbook to your team.", body_st),
    Paragraph("This is the work. There is no shortcut — only reps.", body_st),
    Paragraph("Want the companion toolkit (templates, 1-on-1 scripts, meeting agendas)? DM @ahmedbinnurhussein.", body_st),
    Spacer(1, 1*cm),
    Paragraph("© 2026 @ahmedbinnurhussein — All rights reserved.", S("foot", fontSize=9, alignment=TA_CENTER, textColor=GREY)),
]

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arabic", 8)
    canvas.setFillColor(GREY)
    canvas.drawCentredString(A4[0]/2, 1*cm, "The Arab Manager's Leadership Playbook  ·  @ahmedbinnurhussein")
    canvas.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=2*cm, bottomMargin=2*cm,
                        title="The Arab Manager's Leadership Playbook",
                        author="@ahmedbinnurhussein")
doc.build(story, onFirstPage=lambda c,d: None, onLaterPages=footer)
print("BUILT:", OUT, os.path.getsize(OUT), "bytes")
