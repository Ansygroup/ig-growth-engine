#!/usr/bin/env python3
# Build "The Arab Manager's Leadership OS" - $97 digital product.
# Self-liquid (fillable workbook + 10 ready templates) from the 30 Playbook principles.
import os
_FDIR = os.environ.get("WINDIR", "C:\\Windows") + "\\Fonts"
FONT = os.path.join(_FDIR, "arial.ttf")
FONT_B = os.path.join(_FDIR, "arialbd.ttf")

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                                Table, TableStyle)
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont("Arabic", FONT))
pdfmetrics.registerFont(TTFont("Arabic-Bold", FONT_B))

OUT = r"C:\Users\ansy0\ig-growth-engine\The_Arab_Manager_Leadership_OS.pdf"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

NAVY  = colors.HexColor("#0B2545")
GOLD  = colors.HexColor("#C9A227")
GREY  = colors.HexColor("#4A4A4A")
LIGHT = colors.HexColor("#F2F4F7")
LINE  = colors.HexColor("#1E3E66")

styles = getSampleStyleSheet() if False else {}
def S(name, **kw):
    base = dict(fontName="Arabic", fontSize=11, leading=16, textColor=GREY)
    base.update(kw)
    return ParagraphStyle(name, **base)

title_st  = S("title", fontName="Arabic-Bold", fontSize=26, leading=30, textColor=NAVY, alignment=TA_CENTER)
sub_st    = S("sub", fontSize=13, leading=18, textColor=GOLD, alignment=TA_CENTER)
h2_st     = S("h2", fontName="Arabic-Bold", fontSize=15, leading=20, textColor=NAVY, spaceBefore=10, spaceAfter=6)
h3_st     = S("h3", fontName="Arabic-Bold", fontSize=12, leading=16, textColor=GOLD, spaceBefore=8, spaceAfter=3)
body_st   = S("body", alignment=TA_LEFT, spaceAfter=6)
small_st  = S("small", fontSize=9, leading=13, textColor=GREY)
label_st  = S("label", fontName="Arabic-Bold", fontSize=10, leading=14, textColor=NAVY)
field_st  = S("field", fontSize=10, leading=14, textColor=GREY)

def hr():
    t = Table([[""]], colWidths=[17*cm], rowHeights=[2])
    t.setStyle(TableStyle([("LINEBELOW",(0,0),(-1,-1),1,LINE)]))
    return t

def field_row(label, nlines=1):
    """A fillable line / box."""
    lab = Paragraph(label, label_st)
    h = 16*mm*nlines
    box = Table([[""]], colWidths=[17*cm], rowHeights=[h])
    box.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.75,LINE),
                             ("VALIGN",(0,0),(-1,-1),"TOP"),
                             ("LEFTPADDING",(0,0),(-1,-1),6)]))
    return [lab, box]

story = []

# ---------- COVER ----------
story += [
    Spacer(1, 2.2*cm),
    Paragraph("THE ARAB MANAGER'S", title_st),
    Paragraph("LEADERSHIP OS", title_st),
    Spacer(1, 0.5*cm),
    Paragraph("Turn 30 principles into a system you actually run", sub_st),
    Spacer(1, 1.2*cm),
    Paragraph("The companion operating system to the $19 Playbook — "
              "a fillable workbook + 10 ready-to-use templates.", body_st),
    Spacer(1, 1.0*cm),
    Paragraph("By @ahmedbinnurhussein", S("by", fontSize=12, alignment=TA_CENTER, textColor=GREY)),
    Paragraph("Price: $97", S("price", fontName="Arabic-Bold", fontSize=16, alignment=TA_CENTER, textColor=GOLD)),
    Spacer(1, 0.4*cm),
    Paragraph("Instant download · PDF · fillable", S("ip", fontSize=10, alignment=TA_CENTER, textColor=GREY)),
    PageBreak(),
]

# ---------- WHAT'S INSIDE ----------
story += [
    Paragraph("What's inside", h2_st),
    Paragraph("The $19 Playbook gives you the principles. This OS makes you <b>operate</b> by them. "
              "No theory — just the worksheets and templates you fill in once and reuse for years.", body_st),
    Spacer(1, 0.3*cm),
]
for_items = [
    "A fillable 30-day principle tracker (apply one a day, log it)",
    "Template 01 — Weekly 1-on-1 agenda (fill-in)",
    "Template 02 — Feedback script (praise / correct)",
    "Template 03 — Delegation brief (task + context)",
    "Template 04 — Meeting agenda (no agenda, no meeting)",
    "Template 05 — Hiring scorecard (character vs skill)",
    "Template 06 — Friday review: stop / start / keep",
    "Template 07 — 90-day first-100-days plan",
    "Template 08 — Conflict conversation planner",
    "Template 09 — Focus & deep-work weekly block",
    "Template 10 — 1-pager template (distill any decision)",
]
for it in for_items:
    story.append(Paragraph("• " + it, body_st))
story += [
    Spacer(1, 0.4*cm),
    Paragraph("Total: 10 templates + 1 tracker = the operating system for a manager who wants to be "
              "calm, clear, and respected — not just read about it.", small_st),
    PageBreak(),
]

# ---------- 30-DAY TRACKER ----------
story += [Paragraph("30-Day Principle Tracker", h2_st),
          Paragraph("Each day, write the principle number, one action you took, and the result. "
                    "Leadership is reps. This is your rep log.", body_st),
          Spacer(1, 0.2*cm)]
track = [["Day", "Principle #", "What I did", "Result"]]
for d in range(1, 31):
    track.append([str(d), "", "", ""])
tt = Table(track, colWidths=[1.6*cm, 2.6*cm, 6.4*cm, 6.4*cm], rowHeights=[8*mm]+[7*mm]*30)
tt.setStyle(TableStyle([
    ("BOX",(0,0),(-1,-1),0.75,LINE),
    ("INNERGRID",(0,0),(-1,-1),0.5,LINE),
    ("BACKGROUND",(0,0),(-1,0),NAVY),
    ("TEXTCOLOR",(0,0),(-1,0),colors.white),
    ("FONTNAME",(0,0),(-1,0),"Arabic-Bold"),
    ("FONTNAME",(0,1),(-1,-1),"Arabic"),
    ("FONTSIZE",(0,0),(-1,-1),9),
    ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
    ("LEFTPADDING",(0,0),(-1,-1),4),
]))
story += [tt, PageBreak()]

# ---------- TEMPLATES ----------
templates = [
    ("Template 01 — Weekly 1-on-1 Agenda",
     "Principle 26 (speak last) · 14 (feedback weekly) · 22 (teach).",
     [("Who / when",1),("Top update from them",1),("One thing I'll ask before I tell",1),
      ("Feedback to give (start/stop/keep)",2),("Development: what to teach this week",1),
      ("Commitments (mine + theirs)",1)]),
    ("Template 02 — Feedback Script (Praise / Correct)",
     "Principle 3 (praise in public, correct in private). Use the SBI shape: Situation, Behavior, Impact.",
     [("Type: Praise / Correct",1),("Situation (when/where)",1),
      ("Behavior (what exactly happened)",2),("Impact (why it matters)",1),
      ("What I want next time",1)]),
    ("Template 03 — Delegation Brief",
     "Principle 11 (delegate task, keep context). Don't dump — transfer the why.",
     [("Task",1),("Why it matters (context)",2),("Success looks like",1),
      ("Constraints / don't-do",1),("Check-in rhythm",1),("Decision rights",1)]),
    ("Template 04 — Meeting Agenda",
     "Principle 12 (no agenda, no meeting).",
     [("Goal of this meeting (one line)",1),("Attendees + their input",1),
      ("Agenda items (time-boxed)",2),("Decision needed by end",1),
      ("Owner + due date for actions",1)]),
    ("Template 05 — Hiring Scorecard",
     "Principle 13 (hire for character, train for skill). Score 1-5.",
     [("Candidate",1),("Character signal (from stories)",2),
      ("Skill signal (from test)",1),("Culture add (not fit)",1),
      ("Score / decision",1)]),
    ("Template 06 — Friday Review: Stop / Start / Keep",
     "Principle 14 (unwrap feedback weekly). Run on yourself every Friday.",
     [("STOP (what's draining us)",2),("START (one new habit)",2),
      ("KEEP (working — protect it)",2)]),
    ("Template 07 — 90-Day First-100-Days Plan",
     "Principle 9 (set the standard, live it). Structure your first quarter.",
     [("Days 1-30: listen & map",2),("Days 31-60: one win, one standard set",2),
      ("Days 61-90: delegate + teach",2),("The 3 non-negotiables I'll live",2)]),
    ("Template 08 — Conflict Conversation Planner",
     "Principle 16 (conflict avoided is conflict deferred). Name it kindly, now.",
     [("The issue (one sentence)",1),("What I want for the relationship",1),
      ("My opening line (calm)",2),("Their likely view — I'll ask first",1),
      ("Agreed next step",1)]),
    ("Template 09 — Focus & Deep-Work Block",
     "Principle 15 (protect focus like cash). Plan the week's deep blocks.",
     [("Deep-work hours (batch notifications)",2),("The 3 numbers my team lives by",1),
      ("This week's one completed thing (finish what you start)",1)]),
    ("Template 10 — One-Pager (Distill Any Decision)",
     "Principle 28 (if you can't explain it in one page, you don't understand it).",
     [("Decision in one line",1),("Context (why now)",1),
      ("Options considered",1),("Trade-off I'm accepting",1),
      ("Recommendation + owner + date",1)]),
]

for i,(name,why,fields) in enumerate(templates, start=1):
    story += [Spacer(1, 0.3*cm),
              Paragraph(name, h3_st),
              Paragraph(why, small_st),
              Spacer(1, 0.2*cm)]
    for label, n in fields:
        story += field_row(label, n)
        story.append(Spacer(1, 0.15*cm))
    if i % 2 == 0:
        story.append(PageBreak())
story.append(PageBreak())

# ---------- CLOSING ----------
story += [
    Paragraph("How to use the OS", h2_st),
    Paragraph("1. Print or keep it digital. Fill one template the week you need it.", body_st),
    Paragraph("2. Run the 30-day tracker alongside the Playbook — one principle a day.", body_st),
    Paragraph("3. Teach a template to your team. Leverage scales.", body_st),
    Spacer(1, 0.6*cm),
    Paragraph("This is the work. There is no shortcut — only reps.", sub_st),
    Spacer(1, 0.4*cm),
    Paragraph("© 2026 @ahmedbinnurhussein — All rights reserved.",
              S("foot", fontSize=9, alignment=TA_CENTER, textColor=GREY)),
]

def footer(c, doc):
    c.saveState()
    c.setFont("Arabic", 8)
    c.setFillColor(GREY)
    c.drawCentredString(A4[0]/2, 1*cm, "The Arab Manager's Leadership OS  ·  @ahmedbinnurhussein")
    c.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=2*cm, bottomMargin=2*cm,
                        title="The Arab Manager's Leadership OS",
                        author="@ahmedbinnurhussein")
doc.build(story, onFirstPage=lambda c,d: None, onLaterPages=footer)
print("BUILT:", OUT, os.path.getsize(OUT), "bytes")
