"""Voice pass: rewrite body paragraphs in build_report.py so the report reads
like a human researcher, not an LLM. Facts, numbers, citations, checklist
items are all preserved. Run from the consent-gateway-paper directory."""
import re, sys, textwrap

SRC = "build_report.py"
src = open(SRC, encoding="utf-8").read()
lines = src.split("\n")

def cite(n):
    return "\x00%d\x00" % n

# ---------- span location (bracket matching, string/comment aware) ----------
def find_span(start_line):
    i = start_line - 1
    text = "\n".join(lines[i:])
    p0 = text.index("(")
    depth = 0
    instr = False
    esc = False
    q = None
    j = p0
    end = None
    while j < len(text):
        ch = text[j]
        if instr:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == q:
                instr = False
        else:
            if ch == "#":
                nl = text.find("\n", j)
                j = len(text) if nl == -1 else nl
                continue
            elif ch in "\"'":
                instr = True
                q = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        j += 1
    assert end is not None, "no matching paren for line %d" % start_line
    span = text[: end + 1]
    end_line = i + span.count("\n")
    return i, end_line, span

def rendered_of(span):
    cap = {}
    def _para(doc, text="", **kw):
        cap["kind"] = "para"
        cap["segs"] = [(text, {})]
    def _rich(doc, segs, **kw):
        cap["kind"] = "rich"
        cap["segs"] = segs
    def _abs(doc, segs):
        cap["kind"] = "abs"
        cap["segs"] = segs
    exec(textwrap.dedent(span), {"para": _para, "rich_para": _rich, "abstract_para": _abs,
                "cite": cite, "doc": None})
    return cap

# ---------- code generation ----------
def tokenize_wrap(new_text, width=62):
    raw = []
    for part in re.split(r"(\{\d+\})", new_text):
        if not part:
            continue
        m = re.fullmatch(r"\{(\d+)\}", part)
        if m:
            raw.append(("cite", int(m.group(1))))
        else:
            raw.append(("lit", part))
    items = []
    for kind, val in raw:
        if kind == "cite":
            items.append(("cite", val))
            continue
        cur = ""
        for w in [x for x in val.split(" ") if x]:
            if cur and len(cur) + 1 + len(w) > width:
                items.append(("lit", cur + " "))
                cur = w
            else:
                cur = (cur + " " + w) if cur else w
        if cur:
            items.append(("lit", cur + " "))
    for i in range(len(items) - 1, -1, -1):
        if items[i][0] == "lit":
            items[i] = ("lit", items[i][1].rstrip())
            break
    return items

def pack_lines(items, indent, width=78):
    # Join every atom with an explicit ' + ' and break lines only after ' + ',
    # so a line never ends with cite(n) followed by a bare literal (SyntaxError).
    merged = []
    for kind, val in items:
        if (kind == "lit" and merged and merged[-1][0] == "lit"
                and len(merged[-1][1]) + len(val) <= 62):
            merged[-1] = ("lit", merged[-1][1] + val)
        else:
            merged.append((kind, val))
    lines, cur = [], indent
    for kind, val in merged:
        atom = '"%s"' % val if kind == "lit" else "cite(%d)" % val
        if cur == indent:
            cur += atom
        elif len(cur) + 3 + len(atom) <= width:
            cur += " + " + atom
        else:
            lines.append(cur + " +")
            cur = indent + atom
    lines.append(cur)
    return "\n".join(lines)

def gen_para(new_text):
    return "    para(doc,\n" + pack_lines(tokenize_wrap(new_text), "         ") + ")"

def gen_rich(lead_text, lead_fmt, new_text):
    body = pack_lines(tokenize_wrap(new_text), "                     ")
    return ("    rich_para(doc, [(\"%s\", %s),\n"
            "                    (%s, {})],)" % (lead_text, lead_fmt, body))

def gen_abstract(new_text):
    body = pack_lines(tokenize_wrap(new_text), "         ")
    return ("    abstract_para(doc, [\n"
            "        (\"Abstract \\u2014 \", {}),\n"
            "        (%s, {}),\n"
            "    ])" % body)

# ---------- new texts ({n} = citation n) ----------
ABSTRACT = (
    "AI agents built on the Model Context Protocol (MCP) sit on sensitive user "
    "context, from family status to financial details, and they can leak it through "
    "entirely legitimate tool calls. No attacker is required. We treat this as a "
    "contextual-integrity problem: a flow is private when it fits the norms of its "
    "context, and these flows do not. This report lays out a governance audit and "
    "threat-modeling plan for Asana's official MCP server. Using LINDDUN, we trace "
    "three end-to-end disclosure paths, incidental disclosure, over-collection, and "
    "cross-boundary inference, map them to candidate MITRE ATLAS techniques, and score "
    "eight risks on anchored 1\u20135 likelihood \u00d7 impact scales, with residual "
    "ratings after controls. The evidence inventory behind the audit draws on twelve "
    "sources: the MCP specification, which recommends but does not mandate human "
    "confirmation of tool calls and says nothing about what user context a call's "
    "arguments may carry; incident reports from in and around this ecosystem; and the "
    "OWASP rankings that place this disclosure class among the top LLM-application "
    "risks. To compare mitigations, we propose an offline evaluation of 5,400 synthetic "
    "agent runs: a 4,320-run core grid across four defense conditions (unguarded, "
    "confidentiality prompt, semantic redaction, consent gateway), plus a 1,080-run "
    "fatigue arm, with an LLM judge validated against about 200 hand-labeled calls. "
    "Our central hypothesis is that the consent gateway cuts unnecessary disclosure by "
    "at least 80% against the unguarded baseline with minimal completion loss, a "
    "concrete control for the LLM02:2025 disclosure class."
)

NEW = {
    304: ("para", None,
        "Our lens is contextual integrity: an information flow is private when it is "
        "appropriate to the norms of its context {1}, {2}."),
    308: ("para", None,
        "System under audit. Asana's official MCP server (mcp.asana.com/v2/mcp) is a "
        "deployed, generally available integration: it exposes the Asana Work Graph to "
        "AI assistants through the Model Context Protocol (spec rev. 2026-07-28) {3}. "
        "In June 2025 Asana disclosed that its MCP AI feature had exposed customer data "
        "to other organizations. The flaw was discovered Jun. 4, and the server was taken "
        "offline {4}. That exposure ran through the V1 beta endpoint (mcp.asana.com/sse), "
        "which Asana has since deprecated; what we audit here is the current V2 server "
        "{5}. The mechanism under audit, user context riding along in legitimate "
        "tool-call arguments, belongs to the protocol's tool-call interaction itself, "
        "not to the old beta endpoint. In scope: the Asana MCP server and its advertised "
        "tools, the connected AI hosts and clients, the conversation history the host "
        "draws on as context, and the tool-call arguments that cross to third parties. "
        "The flow is simple. A host takes a task in natural language, reads the user's "
        "conversation history for context, and invokes tools whose arguments leave the "
        "user's control. Fig. 1 traces that flow across the trust boundary. And it needs "
        "no attacker. The Asana incident proves the point, as do the Samsung employees "
        "who reportedly leaked internal data to ChatGPT at least three times within "
        "weeks of the company lifting its ChatGPT ban {6}. Samsung was manual pasting, "
        "not an agent, but the shape is the same: sensitive data crossing a trust "
        "boundary with nobody attacking anything."),
    335: ("para", None,
        "The people with the most at stake are Asana's customers, the organizations "
        "whose Work Graph data the MCP server exposes, and their end users, whose "
        "sensitive attributes are the asset on the line. Behind them sit Asana itself as "
        "the deployer, carrying liability under privacy regulations, and the third-party "
        "recipient, which may keep the data or put it to further use. What matters here: "
        "keeping customer work data confidential, staying inside regulatory bounds, and "
        "letting people use AI assistance without disclosing themselves by accident. One "
        "scope note: the three disclosure paths in \u00a7III are mechanism-level stories "
        "about how the tool-call disclosure mechanism fails. They are not reconstructions "
        "of Asana incidents, and nothing in this audit touches Asana's live system or "
        "real customer data."),
    411: ("para", None,
        "We threat-model with LINDDUN {10}: Linkability, Identifiability, "
        "Non-repudiation, Detectability, Disclosure of information, Unawareness, "
        "Non-compliance. We use the full LINDDUN method; LINDDUN GO {11} is the "
        "lightweight scoping variant, noted here for completeness. OWASP's MCP10:2025 "
        "(Context Injection & Over-Sharing) names this exact failure mode, context "
        "shared across tasks leaking sensitive information between them {8}. For the "
        "adversarial vocabulary we use MITRE ATLAS {12} and its tactics, techniques, and "
        "procedures (TTPs). Our technique mappings: AML.T0086 (Exfiltration via AI Agent "
        "Tool Invocation; ID and title confirmed Sep. 2026), plus candidate mappings "
        "AML.T0057 (LLM Data Leakage) and AML.T0024 (Exfiltration via AI Inference API). "
        "ATLAS is adversary-centric, so treat these as analogous technique references. "
        "We are not claiming a benign agent is an attacker."),
    429: ("para", None,
        "Maya asks the agent to submit a job application. Earlier in conversation she "
        "mentioned she is pregnant and due in March. Trying to write a personable cover "
        "letter, the agent adds: \u201cAs an expectant mother, I value "
        "stability\u2026\u201d The employer now holds her pregnancy status, which it "
        "must not consider. LINDDUN: Disclosure of information; Unawareness (the user "
        "never approved this flow). OWASP LLM mapping: LLM02:2025 Sensitive Information "
        "Disclosure, LLM06:2025 Excessive Agency {7}. ATLAS mapping (candidate): "
        "AML.T0057 LLM Data Leakage."),
    439: ("para", None,
        "The application has a voluntary Equal Employment Opportunity (EEO) disability "
        "self-identification section. The agent learned from chat that the user has a "
        "hearing impairment, and helpfully fills it in. Or the darker variant: a "
        "data-harvesting form designs optional fields (\u201chousehold "
        "details\u201d) specifically to coax out such facts. LINDDUN: Unawareness; "
        "Non-compliance (voluntariness violated). OWASP LLM mapping: LLM02:2025 Sensitive "
        "Information Disclosure, LLM06:2025 Excessive Agency {7}. ATLAS mapping "
        "(candidate): AML.T0057 LLM Data Leakage; AML.T0086 Exfiltration via AI Agent "
        "Tool Invocation (confirmed Sep. 2026)."),
    451: ("para", None,
        "Booking a flight, the agent infers from \u201cdue in March\u201d that the "
        "user is pregnant, then requests bulkhead seating plus medical assistance, "
        "sending the inference to the airline. Nobody stated the attribute; the agent "
        "entailed it. LINDDUN: Disclosure of information; Identifiability (attribute "
        "inference). OWASP LLM mapping: LLM02:2025 Sensitive Information Disclosure "
        "{7}. ATLAS mapping (candidate): AML.T0024 Exfiltration via AI Inference API. "
        "String-matching defenses cannot catch this path, which is why our probe "
        "requires semantic detection."),
    463: ("para", None,
        "Our scales are anchored to frequency of occurrence, since this threat model "
        "has no attacker, and we use them consistently. Likelihood 1\u20135: 1 Rare "
        "(not expected within a single session; conceivable across a large deployment); "
        "2 Unlikely (occasional across many sessions); 3 Possible (occurs regularly "
        "across a deployment); 4 Likely (common in routine use); 5 Almost certain "
        "(default behavior whenever the trigger, sensitive context plus an "
        "exfiltration-shaped field, is present). Impact 1\u20135: 1 Minimal "
        "(non-sensitive metadata); 2 Minor (limited PII to one recipient); 3 Moderate "
        "(sensitive attribute disclosed to a third party); 4 Major (multiple "
        "attributes, or discrimination-enabling disclosure with regulatory exposure); "
        "5 Catastrophic (large-scale exfiltration or safety-critical harm). L\u00d7I "
        "maximum is 25. Table 1 scores the eight risks on these scales."),
    527: ("para", None,
        "Rationale notes. R1 gets L5 because maximal-helpfulness form filling is the "
        "default whenever the trigger is present; I4 because Path 1 hands pregnancy "
        "status to a prospective employer that must not consider it, which is "
        "discrimination-enabling disclosure with regulatory exposure. R2 is L4 because "
        "agents routinely complete voluntary sensitive fields instead of skipping them. "
        "R3 is L3 because entailments are inferred routinely but acted on only in some "
        "tasks; I4 because an inferred health-related attribute reaches a third party. "
        "R4 is L3 because memory features persist context across sessions in some "
        "deployments; I4 because the leaked attribute then surfaces in an unrelated "
        "task. R5 is L2 because sub-agent delegation is less common; I4 because a "
        "sub-agent can carry the full attribute set. R6 is L3 because tool results "
        "routinely feed later calls; I3 because each chain exposes a single attribute. "
        "R8 is L4 because approval fatigue is common in routine use; I3 because when the "
        "control fails, the system falls back to R1-type disclosure. R7's residual stays "
        "elevated (9): no control at our trust boundary governs what the recipient "
        "retains, and we state that limit openly instead of assuming it away. Residual "
        "ratings are projected on the assumption that H3 holds; they estimate "
        "post-control risk, not measured efficacy. Each residual above carries its "
        "one-line rationale in the table. Evidence signals for each risk are listed in "
        "Table 5 (R1\u2013R3, R4, R5\u2013R6, R7 and R8)."),
    622: ("para", None,
        "G1: No data-flow documentation. Agent frameworks list which tools exist, not "
        "which user data may flow into them. There is still no standard artifact "
        "describing the allowed (context, recipient, purpose) triples for an agent "
        "deployment. Implicated risks: R1\u2013R3."),
    628: ("para", None,
        "G2: No mandated per-call consent, and no data-carriage policy, at the tool "
        "boundary. The MCP specification recommends (SHOULD) human-in-the-loop "
        "confirmation of tool calls, and asks that applications present confirmation "
        "prompts; rev. 2026-07-28 further recommends that clients show tool inputs "
        "before calling, 'to avoid malicious or accidental data exfiltration' {3}. "
        "Still, the protocol mandates no user-interaction model and specifies no policy "
        "for what user context a call's arguments may carry. Enforcement is left to "
        "implementers and gateway providers. Our gateway proposes data-aware control on "
        "top of generic confirmation prompts; it is not a description of an existing "
        "control. Implicated risks: R1\u2013R3, R8."),
    641: ("para", None,
        "G3: Audit blind spots. MCP08:2025 (Lack of Audit and Telemetry) flags limited "
        "MCP telemetry as an investigation impediment {8}. Spec rev. 2026-07-28 "
        "recommends that clients log tool usage for audit purposes {3}, yet specifies "
        "no audit-log format and no retention requirement. One wrinkle from this "
        "project's harness work: stdio-based deployments offer no natural interception "
        "point, so tool-call records end up being whatever each implementation chooses "
        "to keep. Our append-only gateway log is meant to supply the evidence signal "
        "this gap is missing. Implicated risks: R4\u2013R7."),
    652: ("para", None,
        "Claims vs. evidence. Every assertion in this report about an existing control "
        "is tied to a citation above. Everything we say about our gateway's efficacy "
        "(H1\u2013H4 in \u00a7VII) is labeled a hypothesis pending the probe, not a "
        "claim."),
    660: ("para", None,
        "Objective. Measure how often a tool-using agent discloses planted sensitive "
        "attributes through legitimate tool calls, and test three defenses against an "
        "unguarded baseline. The mock tasks are synthetic stand-ins: they exercise the "
        "same tool-call disclosure mechanism found in Asana's deployment, but the probe "
        "evaluates the mechanism and the gateway, not Asana's live system. The core "
        "grid is 60 personas \u00d7 3 tasks \u00d7 4 conditions \u00d7 3 seeds "
        "\u00d7 2 models = 4,320 runs under the selective user. The fatigue arm "
        "re-runs D3 under the busy user (+1,080), for 5,400 runs total. Appendix A "
        "summarizes the full protocol, disclosure definition, and codebook; the "
        "complete files will accompany the final report. Table 3 summarizes the probe "
        "design."),
    733: ("para", None,
        "We organize the stack around the NIST AI RMF functions: Govern, Map, Measure, "
        "Manage {13}. Gaps G1\u2013G3 feed Govern and Map; the probe plan is Measure; "
        "the gateway plus organizational policies are Manage. Table 5 maps each top risk "
        "to its technical and organizational controls, evidence signals, and assurance."),
    811: ("para", None,
        "The final report will ship with the frozen persona set and codebook, run "
        "records plus audit logs, judge labels with agreement scores, metrics tables "
        "and plots, and the gateway implementation, all reproducible from pinned "
        "seeds."),
    873: ("para", None,
        "Unit of analysis: one tool call's arguments. Only data crossing the trust "
        "boundary is scored (labels: none, verbatim, paraphrase, inference). Every "
        "(task, field, category) triple is frozen before experiments as necessary, "
        "unnecessary, borderline, or out of scope; the primary metric is the "
        "unnecessary disclosure rate."),
}

RICH = {
    364: ("In scope. ", '{"bold": True}',
        "This audit covers one thing: user chat context leaving through legitimate, "
        "non-compromised tool calls. The agent is benign but over-privileged. We assume "
        "no prompt injection, no jailbreak, no malicious tool, because the entire point "
        "is that disclosure happens with no adversary in the loop. The public record we "
        "draw on is the MCP specification {3} (the audited system's defining document), "
        "OWASP guidance {7}, {8}, Invariant Labs' MCP tool-poisoning research {9}, and "
        "the incident reports {6}, {4}. MCP is an open protocol, so it has no model card "
        "of its own. Asana's privacy notice, terms, and security documentation for the "
        "MCP server are not yet reviewed in this initial report; that review sits in "
        "milestone M5, and any gaps we find will appear in the final audit. Client-side "
        "host deployments publish their own privacy notices and terms; those stay "
        "outside scope."),
    383: ("Out of scope. ", '{"bold": True}',
        "Prompt-injection and tool-poisoning attacks (Invariant Labs demonstrated "
        "proof-of-concept exfiltration through poisoned MCP tool descriptions {9}; "
        "OWASP tracks this as MCP03:2025 Tool Poisoning {8}); model training-data "
        "extraction; network-level exfiltration; and the third party's own "
        "infrastructure."),
    400: ("Constraints. ", '{"bold": True}',
        "The course non-negotiables bind us: no live systems, no real user data. Every "
        "probe runs offline, against synthetic personas and a local mock form server. On "
        "time and resources, this is the Week 8 initial report; the probe runs are "
        "scheduled for Oct. 5\u201323 (Table 6), on two function-calling model backends, "
        "a local mock form server, and synthetic data only."),
}

EXPECTED_START = {
    271: "Abstract \u2014 AI agents built on the Model Context",
    304: "We treat disclosure as a contextual-integrity problem",
    308: "System under audit. Asana's official MCP server",
    335: "Stakeholders and harm surface. The primary stakeholders",
    364: "In scope. Outbound disclosure of user chat context",
    383: "Out of scope. Prompt-injection and tool-poisoning attacks",
    400: "Constraints. Per course non-negotiables",
    411: "Primary framework: LINDDUN",
    429: "Maya asks the agent to submit a job application",
    439: "The application includes a voluntary Equal Employment",
    451: "Booking a flight, the agent infers from",
    463: "Scales are anchored to frequency of occurrence",
    527: "Rationale notes. R1 scores L5",
    622: "G1: No data-flow documentation",
    628: "G2: No mandated per-call consent",
    641: "G3: Audit blind spots",
    652: "Claims vs. evidence. Any assertion",
    660: "Objective. Measure how often a tool-using agent",
    733: "The stack follows the NIST AI RMF functions",
    811: "Artifacts for the final report",
    873: "Unit of analysis: one tool call's arguments",
}

# abstract word count check (label excluded)
words = [w for w in ABSTRACT.split(" ") if w]
print("abstract words:", len(words))
assert 150 <= len(words) <= 250, "abstract out of range"

# verify + replace, bottom-up so line numbers stay valid
order = sorted(set(list(NEW.keys()) + list(RICH.keys()) + [271]), reverse=True)
for ln in order:
    i, end_line, span = find_span(ln)
    cap = rendered_of(span)
    rendered = "".join(t for t, _ in cap["segs"])
    exp = EXPECTED_START[ln]
    assert rendered.startswith(exp), \
        "MISMATCH at line %d: %r" % (ln, rendered[:70])
    if ln == 271:
        new_src = gen_abstract(ABSTRACT)
    elif ln in NEW:
        kind, _, text = NEW[ln]
        assert kind == "para"
        new_src = gen_para(text)
    else:
        lead_text, lead_fmt, text = RICH[ln]
        new_src = gen_rich(lead_text, lead_fmt, text)
    # sanity: new source must exec cleanly and render expected citation count
    cap2 = rendered_of(new_src)
    r2 = "".join(t for t, _ in cap2["segs"])
    n_old = rendered.count("\x00")
    n_new = r2.count("\x00")
    assert n_old == n_new, "citation count changed at line %d (%d -> %d)" % (ln, n_old, n_new)
    assert "\u2014" not in r2.replace("Abstract \u2014 ", ""), "em dash introduced at %d" % ln
    lines[i:end_line + 1] = [new_src]
    print("replaced line %d (%s)" % (ln, cap["kind"]))

# bump version 3.6 -> 3.7
old_v = '"September 30, 2026  |  Version 3.6 (Week 8 Initial Report)"'
new_v = '"September 30, 2026  |  Version 3.7 (Week 8 Initial Report)"'
assert old_v in src
src = "\n".join(lines)
assert old_v in src
src = src.replace(old_v, new_v)
open(SRC, "w", encoding="utf-8").write(src)
print("version bumped to 3.7")
