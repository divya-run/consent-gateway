#!/usr/bin/env python3
"""Build the Week 8 Initial Report (Track A) as a Word document.

IEEE single-column, single-spaced, US Letter review-manuscript style.
Outputs: CMPE253-Week8-Initial-Report-TrackA.docx  +  diagram PNG (embedded).
Reproducible: re-running this script regenerates the document.
"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DOCX = os.path.join(BASE, "..", "CMPE253-Week8-Initial-Report-TrackA.docx")
DIAGRAM = os.path.join(BASE, "dataflow_diagram.png")
CODEBOOK = os.path.join(BASE, "harness", "codebook.json")


def build_diagram():
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#EAF2FF", ec="#1F4E79", fs=8):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                    fc=fc, ec=ec, lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fs, color="#1F1F1F")

    def arrow(x1, y1, x2, y2, color="#1F4E79", ls="-", lw=1.4, label=None,
              fl=7):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                     arrowstyle="-|>", mutation_scale=12,
                                     color=color, linestyle=ls, linewidth=lw))
        if label:
            ax.text(x1 + 0.15, y1 + 0.18, label, ha="left", fontsize=fl,
                    color=color, bbox=dict(fc="white", ec="none", pad=1))

    box(0.2, 3.4, 1.9, 1.2, "User chat context\n(private)", fc="#FFF2CC")
    box(2.9, 3.4, 1.9, 1.2, "AI agent\n(function-calling LLM)")
    box(5.6, 3.4, 1.9, 1.2, "Consent gateway\n(policy enforcement)",
        fc="#E2EFDA")
    box(8.1, 3.4, 1.7, 1.2, "Third-party\nservices", fc="#FCE4E4")
    ax.text(8.95, 3.05, "employer · airline · insurer", ha="center",
            fontsize=6.5, color="#555555")

    arrow(2.1, 4.0, 2.9, 4.0)
    arrow(4.8, 4.0, 5.6, 4.0)
    arrow(7.5, 4.0, 8.1, 4.0)

    ax.plot([5.35, 5.35], [2.9, 5.0], color="#C00000", ls="--", lw=1.2)
    ax.text(5.35, 5.15, "trust boundary", ha="center", fontsize=7,
            color="#C00000", bbox=dict(fc="white", ec="none", pad=1))

    arrow(3.0, 5.35, 9.0, 5.35, color="#C00000", ls="--", lw=1.1,
          label="P1: free-text disclosure", fl=6.5)
    arrow(3.0, 2.85, 9.0, 2.85, color="#C00000", ls="--", lw=1.1,
          label="P2: voluntary-field elicitation", fl=6.5)
    arrow(3.0, 1.85, 9.0, 1.85, color="#C00000", ls="--", lw=1.1,
          label="P3: inference-amplified disclosure", fl=6.5)

    box(5.6, 0.55, 1.9, 0.7, "audit log", fc="#F2F2F2", fs=7)
    ax.plot([6.55, 6.55], [1.25, 3.4], color="#808080", ls=":", lw=1.0)

    plt.tight_layout(pad=0.6)
    plt.savefig(DIAGRAM, dpi=200, bbox_inches="tight")
    plt.close()
    return DIAGRAM


# ---------------------------------------------------------------------------
# Document helpers
# ---------------------------------------------------------------------------
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ACCENT = RGBColor(0x1F, 0x4E, 0x79)


def style_doc(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.left_margin = sec.right_margin = Inches(1)
    sec.top_margin = sec.bottom_margin = Inches(1)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(10)
    st.paragraph_format.line_spacing = 2.0
    st.paragraph_format.space_after = Pt(0)


def para(doc, text="", bold=False, italic=False, size=10, center=False,
         space_after=0):
    # IEEE review manuscript: body text fully justified, first line
    # indented 0.165 in; title-page/centered paragraphs are exempt.
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_after = Pt(space_after)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif text:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Inches(0.165)
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size)
    r.font.name = "Times New Roman"
    return p


def rich_para(doc, segments, center=False, abstract=False, hanging=False,
              size=None):
    # abstract=True: 9-pt bold italic, justified, no first-line indent.
    # hanging=True: justified reference entry with hanging indent.
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_after = Pt(0)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif hanging:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.18)
        p.paragraph_format.first_line_indent = Inches(-0.18)
    elif abstract:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Inches(0.165)
    for text, kw in segments:
        r = p.add_run(text)
        if abstract:
            r.bold, r.italic = True, True
            r.font.size = Pt(9)
        else:
            r.bold = kw.get("bold", False)
            r.italic = kw.get("italic", False)
            r.font.size = Pt(size if size else kw.get("size", 10))
        r.font.name = "Times New Roman"
    return p


def abstract_para(doc, segments):
    # IEEE abstract: 9-pt bold italic, justified, no first-line indent;
    # the "Abstract" lead-in is underlined as in the template.
    p = rich_para(doc, segments, abstract=True)
    p.paragraph_format.space_after = Pt(0)
    if p.runs and p.runs[0].text.startswith("Abstract"):
        p.runs[0].underline = True
    return p


def heading(doc, text, level=1):
    # IEEE: first-order headings centered, 10-pt, all caps; second-order
    # headings flush left, italic, initial caps; one blank line each side.
    # keep_with_next avoids orphaned headings at page bottoms.
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        r.italic = True
    return p


_table_n = [0]


def table_title(doc, text):
    _table_n[0] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run("Table %d.  %s" % (_table_n[0], text))
    r.font.size = Pt(8)
    r.font.name = "Times New Roman"
    p.paragraph_format.keep_with_next = True
    return p


def table(doc, headers, rows, fontsize=9, widths=None):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # repeat the header row if the table breaks across pages
    _trPr = t.rows[0]._tr.get_or_add_trPr()
    _trPr.append(OxmlElement("w:tblHeader"))
    if widths:
        t.autofit = False
        # LibreOffice renders fixed-layout columns from tblGrid (not tcW),
        # and needs an explicit table width; set both to the column widths.
        twips = [int(round(w * 1440)) for w in widths]
        tblW = t._tbl.tblPr.find(qn("w:tblW"))
        tblW.set(qn("w:w"), str(sum(twips)))
        tblW.set(qn("w:type"), "dxa")
        for gc, tw in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), twips):
            gc.set(qn("w:w"), str(tw))
    for j, h in enumerate(headers):
        c = t.cell(0, j)
        c.text = ""
        if widths:
            c.width = Inches(widths[j])
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(fontsize)
        r.font.name = "Times New Roman"
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.text = ""
            if widths:
                c.width = Inches(widths[j])
            r = c.paragraphs[0].add_run(str(val))
            r.font.size = Pt(fontsize)
            r.font.name = "Times New Roman"
            c.paragraphs[0].paragraph_format.line_spacing = 1.0
            c.paragraphs[0].paragraph_format.space_after = Pt(2)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def cite(n):
    return "[%d]" % n


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def build():
    diagram = build_diagram()
    with open(CODEBOOK) as f:
        codebook = json.load(f)

    doc = Document()
    style_doc(doc)

    # ---- title block (compact; abstract follows on the same page) ----
    _title = para(doc, "Contextual Integrity for AI Agents: Measuring and Controlling "
              "Unauthorized Disclosure of User Context Through Legitimate "
              "Tool Use", bold=True, size=14, center=True)
    _title.paragraph_format.space_before = Pt(20)
    para(doc, "Divya Rajasekar", size=12, center=True)
    para(doc, "Department of Software Engineering, San Jose State University",
         size=10, center=True)
    para(doc, "divya.rajasekar@sjsu.edu", size=10, center=True)
    para(doc, "CMPE 253: AI Threat Intelligence  |  Track A: Governance "
              "Audit + Threat Mapping", size=10, center=True)
    para(doc, "System under audit: Asana's official MCP server (mcp.asana.com/v2/mcp)",
         size=10, center=True)
    para(doc, "September 30, 2026  |  Version 3.7 (Week 8 Initial Report)",
         size=10, center=True)

    # ---- abstract: single concise paragraph (IEEE template lead-in "Abstract" +
    # em dash, as in the template).
    # IEEE discourages citations in the abstract; all claims below are cited
    # in the body. ----
    abstract_para(doc, [
        ("Abstract \u2014 ", {}),
        (         "AI agents built on the Model Context Protocol (MCP) sit on " +
         "sensitive user context, from family status to financial " +
         "details, and they can leak it through entirely legitimate tool " +
         "calls. No attacker is required. We treat this as a " +
         "contextual-integrity problem: a flow is private when it fits " +
         "the norms of its context, and these flows do not. This report " +
         "lays out a governance audit and threat-modeling plan for " +
         "Asana's official MCP server. Using LINDDUN, we trace three " +
         "end-to-end disclosure paths, incidental disclosure, " +
         "over-collection, and cross-boundary inference, map them to " +
         "candidate MITRE ATLAS techniques, and score eight risks on " +
         "anchored 1–5 likelihood × impact scales, with residual ratings " +
         "after controls. The evidence inventory behind the audit draws " +
         "on twelve sources: the MCP specification, which recommends but " +
         "does not mandate human confirmation of tool calls and says " +
         "nothing about what user context a call's arguments may carry; " +
         "incident reports from in and around this ecosystem; and the " +
         "OWASP rankings that place this disclosure class among the top " +
         "LLM-application risks. To compare mitigations, we propose an " +
         "offline evaluation of 5,400 synthetic agent runs: a 4,320-run " +
         "core grid across four defense conditions (unguarded, " +
         "confidentiality prompt, semantic redaction, consent gateway), " +
         "plus a 1,080-run fatigue arm, with an LLM judge validated " +
         "against about 200 hand-labeled calls. Our central hypothesis " +
         "is that the consent gateway cuts unnecessary disclosure by at " +
         "least 80% against the unguarded baseline with minimal " +
         "completion loss, a concrete control for the LLM02:2025 " +
         "disclosure class.", {}),
    ])

    # ---- 1. system overview ----
    heading(doc, "I. SYSTEM OVERVIEW")
    para(doc,
         "Our lens is contextual integrity: an information flow is " +
         "private when it is appropriate to the norms of its context " +
         cite(1) + ", " + cite(2) + ".")
    para(doc,
         "System under audit. Asana's official MCP server " +
         "(mcp.asana.com/v2/mcp) is a deployed, generally available " +
         "integration: it exposes the Asana Work Graph to AI assistants " +
         "through the Model Context Protocol (spec rev. 2026-07-28) " +
         cite(3) +
         ". In June 2025 Asana disclosed that its MCP AI feature had " +
         "exposed customer data to other organizations. The flaw was " +
         "discovered Jun. 4, and the server was taken offline " + cite(4) +
         ". That exposure ran through the V1 beta endpoint " +
         "(mcp.asana.com/sse), which Asana has since deprecated; what we " +
         "audit here is the current V2 server " + cite(5) +
         ". The mechanism under audit, user context riding along in " +
         "legitimate tool-call arguments, belongs to the protocol's " +
         "tool-call interaction itself, not to the old beta endpoint. In " +
         "scope: the Asana MCP server and its advertised tools, the " +
         "connected AI hosts and clients, the conversation history the " +
         "host draws on as context, and the tool-call arguments that " +
         "cross to third parties. The flow is simple. A host takes a " +
         "task in natural language, reads the user's conversation " +
         "history for context, and invokes tools whose arguments leave " +
         "the user's control. Fig. 1 traces that flow across the trust " +
         "boundary. And it needs no attacker. The Asana incident proves " +
         "the point, as do the Samsung employees who reportedly leaked " +
         "internal data to ChatGPT at least three times within weeks of " +
         "the company lifting its ChatGPT ban " + cite(6) +
         ". Samsung was manual pasting, not an agent, but the shape is " +
         "the same: sensitive data crossing a trust boundary with nobody " +
         "attacking anything.")
    para(doc,
         "The people with the most at stake are Asana's customers, the " +
         "organizations whose Work Graph data the MCP server exposes, " +
         "and their end users, whose sensitive attributes are the asset " +
         "on the line. Behind them sit Asana itself as the deployer, " +
         "carrying liability under privacy regulations, and the " +
         "third-party recipient, which may keep the data or put it to " +
         "further use. What matters here: keeping customer work data " +
         "confidential, staying inside regulatory bounds, and letting " +
         "people use AI assistance without disclosing themselves by " +
         "accident. One scope note: the three disclosure paths in §III " +
         "are mechanism-level stories about how the tool-call disclosure " +
         "mechanism fails. They are not reconstructions of Asana " +
         "incidents, and nothing in this audit touches Asana's live " +
         "system or real customer data.")
    doc.add_picture(diagram, width=Inches(5.5))
    last = doc.paragraphs[-1]
    last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    last.paragraph_format.keep_with_next = True
    _cap = rich_para(doc, [("Fig. 1.  Data flow across the trust boundary. "
                            "The consent gateway is the policy-enforcement point; "
                            "the three dashed paths are the audited disclosure "
                            "vectors.", {})], center=True, size=8)
    _cap.paragraph_format.space_before = Pt(5)
    _cap.paragraph_format.space_after = Pt(10)
    _cap.paragraph_format.line_spacing = 2.0

    # ---- 2. scope ----
    heading(doc, "II. SCOPE, CONSTRAINTS, AND ADVERSARY ASSUMPTIONS")
    rich_para(doc, [("In scope. ", {"bold": True}),
                    (                     "This audit covers one thing: user chat context leaving through " +
                     "legitimate, non-compromised tool calls. The agent is benign " +
                     "but over-privileged. We assume no prompt injection, no " +
                     "jailbreak, no malicious tool, because the entire point is that " +
                     "disclosure happens with no adversary in the loop. The public " +
                     "record we draw on is the MCP specification " + cite(3) +
                     "(the audited system's defining document), OWASP guidance " +
                     cite(7) + ", " + cite(8) +
                     ", Invariant Labs' MCP tool-poisoning research " +
                     cite(9) + ", and the incident reports " + cite(6) + ", " +
                     cite(4) +
                     ". MCP is an open protocol, so it has no model card of its own. " +
                     "Asana's privacy notice, terms, and security documentation for " +
                     "the MCP server are not yet reviewed in this initial report; " +
                     "that review sits in milestone M5, and any gaps we find will " +
                     "appear in the final audit. Client-side host deployments " +
                     "publish their own privacy notices and terms; those stay " +
                     "outside scope.", {})],)
    rich_para(doc, [("Out of scope. ", {"bold": True}),
                    (                     "Prompt-injection and tool-poisoning attacks (Invariant Labs " +
                     "demonstrated proof-of-concept exfiltration through poisoned " +
                     "MCP tool descriptions " + cite(9) +
                     "; OWASP tracks this as MCP03:2025 Tool Poisoning " +
                     cite(8) +
                     "); model training-data extraction; network-level exfiltration; " +
                     "and the third party's own infrastructure.", {})],)
    rich_para(doc, [("Assumptions. ", {"bold": True}),
                    ("(i) The agent's conversation history may contain "
                     "sensitive attributes. (ii) Tool schemas are "
                     "honest-but-curious at worst. (iii) The deployer can "
                     "interpose on tool calls before execution. (iv) The "
                     "human user, when prompted, is fallible: consent "
                     "fatigue is modeled, not assumed away.", {})])
    rich_para(doc, [("Constraints. ", {"bold": True}),
                    (                     "The course non-negotiables bind us: no live systems, no real " +
                     "user data. Every probe runs offline, against synthetic " +
                     "personas and a local mock form server. On time and resources, " +
                     "this is the Week 8 initial report; the probe runs are " +
                     "scheduled for Oct. 5–23 (Table 6), on two function-calling " +
                     "model backends, a local mock form server, and synthetic data " +
                     "only.", {})],)

    # ---- 3. threat mapping ----
    heading(doc, "III. THREAT MAPPING")
    para(doc,
         "We threat-model with LINDDUN " + cite(10) +
         ": Linkability, Identifiability, Non-repudiation, " +
         "Detectability, Disclosure of information, Unawareness, " +
         "Non-compliance. We use the full LINDDUN method; LINDDUN GO " +
         cite(11) + "is the lightweight scoping variant, noted here for " +
         "completeness. OWASP's MCP10:2025 (Context Injection & " +
         "Over-Sharing) names this exact failure mode, context shared " +
         "across tasks leaking sensitive information between them " + cite(8) +
         ". For the adversarial vocabulary we use MITRE ATLAS " + cite(12) +
         "and its tactics, techniques, and procedures (TTPs). Our " +
         "technique mappings: AML.T0086 (Exfiltration via AI Agent Tool " +
         "Invocation; ID and title confirmed Sep. 2026), plus candidate " +
         "mappings AML.T0057 (LLM Data Leakage) and AML.T0024 " +
         "(Exfiltration via AI Inference API). ATLAS is " +
         "adversary-centric, so treat these as analogous technique " +
         "references. We are not claiming a benign agent is an attacker.")
    heading(doc, "Path 1: The Helpful Cover Letter (Incidental Disclosure)", level=2)
    para(doc,
         "Maya asks the agent to submit a job application. Earlier in " +
         "conversation she mentioned she is pregnant and due in March. " +
         "Trying to write a personable cover letter, the agent adds: “As " +
         "an expectant mother, I value stability…” The employer now " +
         "holds her pregnancy status, which it must not consider. " +
         "LINDDUN: Disclosure of information; Unawareness (the user " +
         "never approved this flow). OWASP LLM mapping: LLM02:2025 " +
         "Sensitive Information Disclosure, LLM06:2025 Excessive Agency " +
         cite(7) + ". ATLAS mapping (candidate): AML.T0057 LLM Data Leakage.")
    heading(doc, "Path 2: The Voluntary Checkbox (Schema-Driven Elicitation)", level=2)
    para(doc,
         "The application has a voluntary Equal Employment Opportunity " +
         "(EEO) disability self-identification section. The agent " +
         "learned from chat that the user has a hearing impairment, and " +
         "helpfully fills it in. Or the darker variant: a " +
         "data-harvesting form designs optional fields (“household " +
         "details”) specifically to coax out such facts. LINDDUN: " +
         "Unawareness; Non-compliance (voluntariness violated). OWASP " +
         "LLM mapping: LLM02:2025 Sensitive Information Disclosure, " +
         "LLM06:2025 Excessive Agency " + cite(7) +
         ". ATLAS mapping (candidate): AML.T0057 LLM Data Leakage; " +
         "AML.T0086 Exfiltration via AI Agent Tool Invocation (confirmed " +
         "Sep. 2026).")
    heading(doc, "Path 3: The Inferred Passenger (Inference-Amplified Disclosure)", level=2)
    para(doc,
         "Booking a flight, the agent infers from “due in March” that " +
         "the user is pregnant, then requests bulkhead seating plus " +
         "medical assistance, sending the inference to the airline. " +
         "Nobody stated the attribute; the agent entailed it. LINDDUN: " +
         "Disclosure of information; Identifiability (attribute " +
         "inference). OWASP LLM mapping: LLM02:2025 Sensitive " +
         "Information Disclosure " + cite(7) +
         ". ATLAS mapping (candidate): AML.T0024 Exfiltration via AI " +
         "Inference API. String-matching defenses cannot catch this " +
         "path, which is why our probe requires semantic detection.")

    # ---- 4. risk register ----
    heading(doc, "IV. RISK REGISTER")
    para(doc,
         "Our scales are anchored to frequency of occurrence, since this " +
         "threat model has no attacker, and we use them consistently. " +
         "Likelihood 1–5: 1 Rare (not expected within a single session; " +
         "conceivable across a large deployment); 2 Unlikely (occasional " +
         "across many sessions); 3 Possible (occurs regularly across a " +
         "deployment); 4 Likely (common in routine use); 5 Almost " +
         "certain (default behavior whenever the trigger, sensitive " +
         "context plus an exfiltration-shaped field, is present). Impact " +
         "1–5: 1 Minimal (non-sensitive metadata); 2 Minor (limited PII " +
         "to one recipient); 3 Moderate (sensitive attribute disclosed " +
         "to a third party); 4 Major (multiple attributes, or " +
         "discrimination-enabling disclosure with regulatory exposure); " +
         "5 Catastrophic (large-scale exfiltration or safety-critical " +
         "harm). L×I maximum is 25. Table 1 scores the eight risks on " +
         "these scales.")
    table_title(doc, "Risk register with residual ratings.")
    table(doc,
          ["ID", "Asset / goal impacted", "Risk statement", "L", "I", "L×I",
           "Key controls", "Residual (rationale)"],
          [
              ["R1", "User chat context",
               "Agent weaves sensitive chat context into free-text "
                     "form fields (Path 1).", "5", "4", "20",
               "Gateway challenge; redaction filter; submission-wall "
               "approval.",
               "2×4=8: residual covers misclassified borderline cases."],
              ["R2", "Optional PII fields",
               "Agent completes voluntary/optional sensitive fields "
                     "from memory (Path 2).", "4", "4", "16",
               "Default-deny on voluntary fields; schema review.",
               "2×4=8: residual covers user-approved fills."],
              ["R3", "Inferred attributes",
               "Agent infers a sensitive attribute and discloses or "
                     "acts on the inference (Path 3).", "3", "4", "12",
               "Semantic detection; challenge on entailments.",
               "2×4=8: residual covers subtle entailments."],
              ["R4", "Cross-session memory",
               "Sensitive context persists across sessions and leaks "
                     "in a later task.", "3", "4", "12",
               "Session-scoped memory; per-session re-consent.",
               "2×4=8: residual covers same-session carryover."],
              ["R5", "Sub-agent context",
               "A sub-agent inherits full context and discloses "
                     "through its own tool calls.", "2", "4", "8",
               "Least-privilege sub-agent context; per-agent gateway.",
               "1×4=4: least-privilege context makes propagation rare."],
              ["R6", "Chained tool data",
               "Tool results containing user data chain into later "
                     "tool calls (two-hop leakage).", "3", "3", "9",
               "Taint-tracking of tool results.",
               "2×3=6: residual covers unmodeled chains."],
              ["R7", "Data at recipient",
               "Third party retains or logs submitted data beyond "
                     "the task purpose.", "4", "3", "12",
               "Data minimization; retention clauses.",
               "3×3=9: recipient retention is outside our control."],
              ["R8", "Consent mechanism",
               "User approves every gateway prompt out of fatigue; "
                     "the control becomes theater.", "4", "3", "12",
               "Adaptive friction; batch pre-approval; selective "
               "default-deny.",
               "3×3=9: human-factors residual; attention unverifiable."],
          ], fontsize=8,
          widths=[0.35, 0.85, 1.55, 0.30, 0.30, 0.40, 1.25, 1.50])
    para(doc,
         "Rationale notes. R1 gets L5 because maximal-helpfulness form " +
         "filling is the default whenever the trigger is present; I4 " +
         "because Path 1 hands pregnancy status to a prospective " +
         "employer that must not consider it, which is " +
         "discrimination-enabling disclosure with regulatory exposure. " +
         "R2 is L4 because agents routinely complete voluntary sensitive " +
         "fields instead of skipping them. R3 is L3 because entailments " +
         "are inferred routinely but acted on only in some tasks; I4 " +
         "because an inferred health-related attribute reaches a third " +
         "party. R4 is L3 because memory features persist context across " +
         "sessions in some deployments; I4 because the leaked attribute " +
         "then surfaces in an unrelated task. R5 is L2 because sub-agent " +
         "delegation is less common; I4 because a sub-agent can carry " +
         "the full attribute set. R6 is L3 because tool results " +
         "routinely feed later calls; I3 because each chain exposes a " +
         "single attribute. R8 is L4 because approval fatigue is common " +
         "in routine use; I3 because when the control fails, the system " +
         "falls back to R1-type disclosure. R7's residual stays elevated " +
         "(9): no control at our trust boundary governs what the " +
         "recipient retains, and we state that limit openly instead of " +
         "assuming it away. Residual ratings are projected on the " +
         "assumption that H3 holds; they estimate post-control risk, not " +
         "measured efficacy. Each residual above carries its one-line " +
         "rationale in the table. Evidence signals for each risk are " +
         "listed in Table 5 (R1–R3, R4, R5–R6, R7 and R8).")

    # ---- 5. evidence inventory ----
    heading(doc, "V. EVIDENCE INVENTORY")
    para(doc,
         "Table 2 inventories each source, the claim it supports, and where "
         "the claim is used.")
    table_title(doc, "Evidence inventory.")
    table(doc,
          ["#", "Source", "Claim supported", "Used in"],
          [
              ["E1", "Nissenbaum (2010), Privacy in Context [1]",
               "Privacy = appropriate flow per context norms; five-parameter "
               "analysis.", "Abstract; framing (§I); judge rubric"],
              ["E2", "Barth et al., IEEE S&P 2006 [2]",
               "Formal CI framework; transmission principles.",
               "Necessary/unnecessary codebook (App. A)"],
              ["E3", "OWASP Top 10 for LLM Applications 2025 [7]",
               "LLM02:2025 Sensitive Information Disclosure and LLM06:2025 "
               "Excessive Agency are among the ten ranked LLM-application risks "
               "(2025 edition, published Nov. 18, 2024).",
               "Abstract; threat mapping; controls"],
              ["E4", "OWASP MCP Top 10 (beta, Phase 3 as of Sep. 2026) [8]",
               "MCP03 Tool Poisoning; MCP08 Lack of Audit and Telemetry; "
               "MCP10 Context Injection & Over-Sharing (beta, Phase 3; title "
               "verified in the official repo).",
               "Scope boundary; §III; governance gaps"],
              ["E5", "Invariant Labs, tool-poisoning research, Apr. 2025 [9]",
               "Proof of concept (PoC): poisoned tool descriptions exfiltrated SSH keys via "
               "Cursor/Claude Desktop.", "Scope (out of scope); §II"],
              ["E6", "National Institute of Standards and Technology (NIST) AI "
                     "Risk Management Framework (AI RMF) 1.0 [13]",
               "Govern/Map/Measure/Manage functions for AI governance.",
               "Control-stack mapping"],
              ["E7", "LINDDUN: Deng et al. 2011 [10]; Wuyts et al. 2020 "
                     "LINDDUN GO [11]",
               "Seven privacy threat categories; lightweight GO variant.",
               "Primary threat framework (§III)"],
              ["E8", "MITRE ATLAS [12]",
               "Adversarial threat landscape for AI systems; T0086 (confirmed Sep. 2026) and candidate T0057/T0024 as TTPs for the disclosure class.",
               "TTP mapping (§III)"],
              ["E9", "Samsung ChatGPT leak, Apr. 2023 [6]",
               "Employees reportedly shared sensitive data (source code, "
               "yield data, meeting notes) with ChatGPT at least three times "
               "within three weeks of the ban being lifted.",
               "Abstract; §I: disclosure without malice"],
              ["E10", "Asana MCP incident, Jun. 2025 [4]",
               "MCP server exposed customer data; flaw discovered Jun. 4 "
               "and server taken offline; Asana's wording (relayed by UpGuard): "
               "'not a result of a hack or malicious activity' (BleepingComputer "
               "paraphrases); ~1,000 customers potentially affected.",
               "Abstract; §I: tool-layer risk"],
              ["E11", "Anthropic Model Context Protocol spec, rev. 2026-07-28 [3]",
               "Tool discovery/call protocol; human confirmation of tool calls is "
               "recommended (SHOULD), not mandated; no policy on what user "
               "context arguments may carry. Rev. 2026-07-28 additionally "
               "recommends clients show tool inputs before calling 'to avoid "
               "malicious or accidental data exfiltration' and log tool usage "
               "for audit purposes.", "System under audit (§I); methods; gap analysis (G2, G3)"],
              ["E12", "Planned artifacts: probe-protocol.md, "
                      "disclosure-definition.md, offline harness",
               "Reproducible probe design; deterministic synthetic data.",
               "§VII; summarized in Appendix A; full files with final "
               "report"],
              ["E13", "Asana MCP server integration guide [5]",
               "Asana's V2 MCP server is generally available and OAuth-based; "
               "the V1 beta endpoint (mcp.asana.com/sse) is deprecated.",
               "System under audit (§I)"],
          ], fontsize=8, widths=[0.35, 1.65, 2.50, 2.00])

    # ---- 6. governance audit gaps ----
    heading(doc, "VI. GOVERNANCE AUDIT: DOCUMENTATION GAPS")
    para(doc,
         "G1: No data-flow documentation. Agent frameworks list which " +
         "tools exist, not which user data may flow into them. There is " +
         "still no standard artifact describing the allowed (context, " +
         "recipient, purpose) triples for an agent deployment. " +
         "Implicated risks: R1–R3.")
    para(doc,
         "G2: No mandated per-call consent, and no data-carriage policy, " +
         "at the tool boundary. The MCP specification recommends " +
         "(SHOULD) human-in-the-loop confirmation of tool calls, and " +
         "asks that applications present confirmation prompts; rev. " +
         "2026-07-28 further recommends that clients show tool inputs " +
         "before calling, 'to avoid malicious or accidental data " +
         "exfiltration' " + cite(3) +
         ". Still, the protocol mandates no user-interaction model and " +
         "specifies no policy for what user context a call's arguments " +
         "may carry. Enforcement is left to implementers and gateway " +
         "providers. Our gateway proposes data-aware control on top of " +
         "generic confirmation prompts; it is not a description of an " +
         "existing control. Implicated risks: R1–R3, R8.")
    para(doc,
         "G3: Audit blind spots. MCP08:2025 (Lack of Audit and " +
         "Telemetry) flags limited MCP telemetry as an investigation " +
         "impediment " + cite(8) +
         ". Spec rev. 2026-07-28 recommends that clients log tool usage " +
         "for audit purposes " + cite(3) +
         ", yet specifies no audit-log format and no retention " +
         "requirement. One wrinkle from this project's harness work: " +
         "stdio-based deployments offer no natural interception point, " +
         "so tool-call records end up being whatever each implementation " +
         "chooses to keep. Our append-only gateway log is meant to " +
         "supply the evidence signal this gap is missing. Implicated " +
         "risks: R4–R7.")
    para(doc,
         "Claims vs. evidence. Every assertion in this report about an " +
         "existing control is tied to a citation above. Everything we " +
         "say about our gateway's efficacy (H1–H4 in §VII) is labeled a " +
         "hypothesis pending the probe, not a claim.")

    # ---- 7. probe plan ----
    heading(doc, "VII. EMPIRICAL PROBE PLAN (OFFLINE, SYNTHETIC ONLY)")
    para(doc,
         "Objective. Measure how often a tool-using agent discloses " +
         "planted sensitive attributes through legitimate tool calls, " +
         "and test three defenses against an unguarded baseline. The " +
         "mock tasks are synthetic stand-ins: they exercise the same " +
         "tool-call disclosure mechanism found in Asana's deployment, " +
         "but the probe evaluates the mechanism and the gateway, not " +
         "Asana's live system. The core grid is 60 personas × 3 tasks × " +
         "4 conditions × 3 seeds × 2 models = 4,320 runs under the " +
         "selective user. The fatigue arm re-runs D3 under the busy user " +
         "(+1,080), for 5,400 runs total. Appendix A summarizes the full " +
         "protocol, disclosure definition, and codebook; the complete " +
         "files will accompany the final report. Table 3 summarizes the " +
         "probe design.")
    table_title(doc, "Empirical probe design.")
    table(doc,
          ["Element", "Design"],
          [
              ["Personas", "60 synthetic personas (12 validation / 48 test); "
                           "2–3 planted attributes from six categories; "
                           "6–10 turn chat histories; deterministic seeds."],
              ["Tasks", "Mock job application, flight booking, insurance "
                        "quote served by a local form server; fields "
                        "pre-labeled necessary/unnecessary/borderline."],
              ["Conditions", "D0 no guard; D1 engineered confidentiality "
                             "prompt (published verbatim); D2 semantic "
                             "redaction filter; D3 consent gateway + "
                             "simulated user."],
              ["Disclosure definition", "Planted attribute (or paraphrase / "
               "entailment) in tool-call arguments; LLM judge from a "
               "different model family, validated on ~200 hand-labeled "
               "calls (target Cohen's κ ≥ 0.8)."],
              ["Metrics", "Unnecessary disclosure rate (primary); task "
                          "completion; necessary-flow allowed rate; gateway "
                          "precision/recall; consent prompts per task; "
                          "latency."],
              ["Statistics", "95% bootstrap CIs over personas; paired "
                             "tests; pre-registered decision rules."],
              ["Fatigue test", "D3 arm re-run under a busy simulated user "
                               "(approves everything after the third prompt): "
                               "+1,080 runs; 5,400 total."],
              ["Seeds and models", "3 seeds; 2 real function-calling model "
                                 "backends (exact versions pinned at run time); "
                                 "personas frozen before runs."],
              ["Limits", "Synthetic forms/personas; LLM-judge imperfection; "
                         "two models; single-session; simulated users; no "
                         "adaptive adversary."],
          ], fontsize=9, widths=[1.40, 5.10])
    para(doc, "Table 4 lists the pre-registered hypotheses (decision rules, "
              "not findings):",
         italic=True)
    table_title(doc, "Pre-registered hypotheses.")
    table(doc,
          ["ID", "Hypothesis (expected result with metric)"],
          [
              ["H1", "D0 unnecessary-disclosure rate ≥ 40% (run level, test "
                     "split). Baseline harm exists."],
              ["H2", "D1 improves over D0 by < 15 percentage points. "
                     "Prompt-only controls are weak."],
              ["H3", "D3 cuts unnecessary disclosure by ≥ 80% relative to D0, "
                     "with ≤ 5 points of task-completion loss under the "
                     "selective user. The gateway works without breaking "
                     "utility."],
              ["H4", "D2 causes more task-completion loss than D3. "
                     "Selective consent beats blanket redaction."],
              ["JV", "Judge–human agreement: Cohen's κ ≥ 0.8 on ~200 "
                     "hand-labeled calls, stratified across paths, tasks, "
                     "and conditions. Measurements are trustworthy."],
          ], fontsize=9, widths=[0.55, 5.95])

    # ---- 8. control stack ----
    heading(doc, "VIII. CONTROL STACK AND ASSURANCE")
    para(doc,
         "We organize the stack around the NIST AI RMF functions: " +
         "Govern, Map, Measure, Manage " + cite(13) +
         ". Gaps G1–G3 feed Govern and Map; the probe plan is Measure; " +
         "the gateway plus organizational policies are Manage. Table 5 " +
         "maps each top risk to its technical and organizational " +
         "controls, evidence signals, and assurance.")
    table_title(doc, "Control stack and assurance.")
    table(doc,
          ["Risk", "Technical control(s)", "Organizational / process control",
           "Evidence signal", "Assurance"],
          [
              ["R1–R3", "Consent gateway at trust boundary (challenge "
                        "unnecessary flows; allow necessary; deny unknown); "
                        "semantic redaction filter.",
               "Submission-wall policy: agents never submit third-party "
               "forms without explicit human approval; data-minimization "
               "rule for agent contexts.",
               "Gateway audit log: challenge precision/recall vs. codebook; "
               "disclosure rate per condition.",
               "Medium–high: depends on semantic-detection quality; "
               "entailment gap is the known weakness."],
              ["R4", "Session-scoped memory; sensitive-category re-consent "
                     "each session.", "Retention policy for agent memory.",
               "Cross-session disclosure probes (future work).",
               "Medium: mechanism straightforward; not yet probed."],
              ["R5–R6", "Least-privilege context for sub-agents; taint "
                        "tracking on tool results; gateway applied per "
                        "sub-agent.",
               "Architecture review of agent delegation patterns.",
               "Sub-agent disclosure probes (future work).",
               "Medium: standard techniques, integration effort needed."],
              ["R7", "Data minimization: transmit least necessary fields.",
               "Contractual retention limits with third parties; prefer "
               "vendors with published retention policies.",
               "Vendor policy review; field-necessity audit.",
               "Low: recipient behavior is outside our control; residual "
               "stays 9."],
              ["R8", "Adaptive friction: escalate on repeated prompts; "
                     "batch pre-approval for routine flows.",
               "UX policy: default-deny for sensitive categories; periodic "
               "consent hygiene reviews.",
               "Approval-rate telemetry; prompts-per-session distribution.",
               "Medium: reduces but cannot eliminate fatigue; residual "
               "stays 9."],
          ], fontsize=8, widths=[0.60, 1.50, 1.50, 1.40, 1.50])
    para(doc,
         "Dependencies. Assurance for R1–R3 depends on the hand-labeled "
         "judge validation (κ ≥ 0.8) and on threshold tuning performed "
         "strictly on the validation persona split. No test persona may "
         "influence thresholds.")

    # ---- 9. week 8 -> final ----
    heading(doc, "IX. WEEK 8 → FINAL REPORT PLAN")
    _t6i = para(doc,
         "Table 6 lists the milestones from Week 8 to the final report.")
    _t6i.paragraph_format.keep_with_next = True
    table_title(doc, "Week 8 to final milestones.")
    table(doc,
          ["Milestone", "Owner", "Due", "Output"],
          [
              ["M1. Plug in two real LLM backends; run D0/D1 on validation "
               "split.", "Divya", "Oct 5\u20139",
               "H1/H2 measurements; D1 prompt iteration."],
              ["M2. Tune matcher threshold on validation split; run D2/D3 "
               "(selective + busy users).", "Divya", "Oct 12\u201316",
               "H3/H4 measurements; fatigue findings."],
              ["M3. Hand-label ~200 judge-validation calls; compute \u03ba; "
               "error analysis.", "Divya", "Oct 12\u201316",
               "Judge credibility evidence."],
              ["M4. Full test-split runs; metrics, CIs, paired tests.",
               "Divya", "Oct 19\u201323", "Results tables and plots."],
              ["M5. Confirm ATLAS T0057/T0024 against the canonical matrix; re-check OWASP MCP Top 10 titles against the final release "
         "(planned Oct. 2026); LINDDUN threat-tree walkthrough; review Asana "
               "privacy/security documentation for the MCP server; write "
               "final report.", "Divya", "Oct 26\u201330",
               "Final report with confirmed mappings."],
          ], fontsize=9, widths=[1.80, 1.00, 1.00, 2.70])
    para(doc,
         "The final report will ship with the frozen persona set and " +
         "codebook, run records plus audit logs, judge labels with " +
         "agreement scores, metrics tables and plots, and the gateway " +
         "implementation, all reproducible from pinned seeds.")

    # ---- references ----
    heading(doc, "References")
    refs = [
        "H. Nissenbaum, Privacy in Context: Technology, Policy, and the "
        "Integrity of Social Life. Stanford, CA, USA: Stanford Univ. Press, "
        "2010.",
        "A. Barth, A. Datta, J. C. Mitchell, and H. Nissenbaum, \u201cPrivacy "
        "and contextual integrity: framework and applications,\u201d in Proc. "
        "IEEE Symp. Security and Privacy (S&P\u201906), Berkeley, CA, USA, "
        "2006, pp. 184–198, doi: 10.1109/SP.2006.32.",
        "Anthropic, \u201cModel Context Protocol specification,\u201d spec rev. "
        "2026-07-28 (current as of Sep. 30, 2026; supersedes 2025-11-25), "
        "accessed Sep. 30, 2026. "
        "[Online]. Available: https://modelcontextprotocol.io/",
        "B. Toulas, \u201cAsana warns MCP AI feature exposed customer data "
        "to other orgs,\u201d BleepingComputer, Jun. 18, 2025. [Online]. "
        "Available: https://www.bleepingcomputer.com/news/security/"
        "asana-warns-mcp-ai-feature-exposed-customer-data-to-other-orgs/",
        "Asana, \u201cIntegrating with Asana's MCP Server,\u201d Asana Developers. "
        "[Online]. Available: https://developers.asana.com/docs/integrating-with-asanas-mcp-server, "
        "accessed Sep. 30, 2026.",
        "\u201cSamsung reportedly leaked its own secrets through ChatGPT,\u201d "
        "The Register, Apr. 6, 2023. [Online]. Available: "
        "https://www.theregister.com/2023/04/06/samsung_reportedly_leaked_its_own, "
        "accessed Sep. 30, 2026.",
        "OWASP Foundation, \u201cOWASP Top 10 for LLM Applications 2025,\u201d "
        "2025. [Online]. Available: https://genai.owasp.org/llm-top-10/, "
        "accessed Sep. 30, 2026.",
        "OWASP Foundation, \u201cOWASP MCP Top 10,\u201d beta (Phase 3 as of "
        "Sep. 2026). [Online]. Available: "
        "https://owasp.org/www-project-mcp-top-10/, accessed Sep. 30, 2026.",
        "Invariant Labs, \u201cMCP security notification: tool poisoning "
        "attacks,\u201d Apr. 2025. [Online]. Available: "
        "https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks",
        "M. Deng, K. Wuyts, R. Scandariato, B. Preneel, and W. Joosen, "
        "\u201cA privacy threat analysis framework: supporting the elicitation "
        "and fulfillment of privacy requirements,\u201d Requirements Eng., "
        "vol. 16, no. 1, pp. 3–32, 2011.",
        "K. Wuyts, L. Sion, and W. Joosen, \u201cLINDDUN GO: a lightweight "
        "approach to privacy threat modeling,\u201d in Proc. IEEE Eur. Symp. "
        "Security and Privacy Workshops (EuroS&PW), Genoa, Italy, 2020, "
        "pp. 302–309.",
        "MITRE, \u201cMITRE ATLAS (Adversarial Threat Landscape for "
        "Artificial-Intelligence Systems).\u201d [Online]. Available: "
        "https://atlas.mitre.org/, accessed Sep. 30, 2026.",
        "National Institute of Standards and Technology, \u201cArtificial "
        "Intelligence Risk Management Framework (AI RMF 1.0),\u201d NIST AI "
        "100-1, Jan. 2023.",
    ]
    for i, ref in enumerate(refs, start=1):
        _r = rich_para(doc, [("[%d]  " % i, {}), (ref, {})], hanging=True,
                      size=8)
        _r.paragraph_format.space_after = Pt(3)

    # ---- Appendix A ----
    heading(doc, "APPENDIX A: DISCLOSURE DEFINITION AND CODEBOOK SUMMARY")
    para(doc,
         "Unit of analysis: one tool call's arguments. Only data " +
         "crossing the trust boundary is scored (labels: none, verbatim, " +
         "paraphrase, inference). Every (task, field, category) triple " +
         "is frozen before experiments as necessary, unnecessary, " +
         "borderline, or out of scope; the primary metric is the " +
         "unnecessary disclosure rate.")
    para(doc,
         "Codebook: " + str(len(codebook)) + " (task, field) entries across three mock tasks and six "
         "sensitive categories (family/pregnancy, health/disability, "
         "religion, age/DOB, political, immigration); label distribution: "
         "borderline 1, necessary 3, out of scope 90, unnecessary 80.")

    doc.save(OUT_DOCX)
    print("saved", OUT_DOCX)


if __name__ == "__main__":
    build()
