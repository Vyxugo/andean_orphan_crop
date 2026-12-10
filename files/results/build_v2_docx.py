# -*- coding: utf-8 -*-
"""
Build Diversity_v2 manuscript with tracked changes shown in RED.
Pending items that need input from the team are RED + YELLOW highlight.
Source: manuscript/Diversity_2026-11-19.docx  ->  manuscript/v2/Diversity_v2_red.docx
"""
import copy, difflib, re, sys
from pathlib import Path
import docx
from docx.shared import RGBColor, Emu
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "manuscript" / "Diversity_2026-11-19.docx"
OUT = ROOT / "manuscript" / "v2" / (sys.argv[1] if len(sys.argv) > 1 else "Diversity_v2_red.docx")
FIG = ROOT / "manuscript" / "v2"
RED = RGBColor(0xC0, 0x00, 0x00)

# ---------------------------------------------------------------- italics
BINOMIALS = [
    "Amaranthus caudatus", "Arracacia xanthorrhiza", "Chenopodium pallidicaule",
    "Chenopodium quinoa", "Lepidium meyenii", "Lupinus mutabilis", "Oxalis tuberosa",
    "Salvia hispanica", "Smallanthus sonchifolius", "Tropaeolum tuberosum",
    "Ullucus tuberosus", "Lepidium peruvianum", "Polymnia sonchifolia", "Polymnia edulis",
    "Amaranthus hypochondriacus", "Amaranthus cruentus", "Amaranthus tricolor",
    "Solanum tuberosum", "Peronospora variabilis",
]
ABBR = ["A. caudatus", "A. xanthorrhiza", "C. pallidicaule", "C. quinoa", "L. meyenii",
        "L. mutabilis", "O. tuberosa", "S. hispanica", "S. sonchifolius", "T. tuberosum",
        "U. tuberosus", "P. edulis", "P. sonchifolia"]
LATIN = ["ex situ", "in situ", "in vitro", "Ex situ", "Ex Situ"]
ital_re = re.compile(
    "|".join(re.escape(t) for t in sorted(BINOMIALS + ABBR + LATIN, key=len, reverse=True))
    + r"|(?<![A-Za-z])P(?= ?[=<>≤])")

def italic_mask(text):
    m = [False] * len(text)
    for mt in ital_re.finditer(text):
        for i in range(mt.start(), mt.end()):
            m[i] = True
    return m

# ---------------------------------------------------------------- helpers
def parse_markup(s):
    """[[...]] -> pending (highlight). Returns plain text and highlight mask."""
    out, hl, i = [], [], 0
    for part in re.split(r"(\[\[.*?\]\])", s):
        if part.startswith("[[") and part.endswith("]]"):
            body = part[2:-2]
            out.append(body); hl += [True] * len(body)
        else:
            out.append(part); hl += [False] * len(part)
    return "".join(out), hl

def red_mask(old, new):
    tok = lambda s: re.findall(r"\s+|[^\s]+", s)
    a, b = tok(old), tok(new)
    mask, pos = [], 0
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        seg = "".join(b[j1:j2])
        flag = op in ("replace", "insert")
        if flag:  # do not colour pure whitespace
            mask += [not c.isspace() or flag for c in seg]
        else:
            mask += [False] * len(seg)
    return mask

def template_rpr(p):
    for r in p.runs:
        rpr = r._r.find(qn("w:rPr"))
        if rpr is not None:
            t = copy.deepcopy(rpr)
            for tag in ("w:i", "w:iCs", "w:color", "w:highlight", "w:b", "w:vertAlign"):
                for e in t.findall(qn(tag)):
                    t.remove(e)
            return t
    return None

def write_runs(p, text, red, hl, ital, rpr_tpl=None, bold=None):
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    i = 0
    while i < len(text):
        j = i
        key = (red[i], hl[i], ital[i])
        while j < len(text) and (red[j], hl[j], ital[j]) == key:
            j += 1
        r = p.add_run(text[i:j])
        if rpr_tpl is not None:
            r._r.insert(0, copy.deepcopy(rpr_tpl))
        if key[0]:
            r.font.color.rgb = RED
        if key[1]:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if key[2]:
            r.italic = True
        if bold:
            r.bold = True
        i = j

# ---------------------------------------------------------------- figure renumbering
# Old 12 figures -> 9 figures: 3+4 -> 3A/3B, 5 -> 4, 6+7 -> 5A/5B, 8+9 -> 6A/6B, 10 -> 7, 11 -> 8, 12 -> 9
REF_MAP = {3: "3A", 4: "3B", 5: "4", 6: "5A", 7: "5B", 8: "6A", 9: "6B", 10: "7", 11: "8", 12: "9"}
CAP_MAP = {3: "3", 5: "4", 6: "5", 8: "6", 10: "7", 11: "8", 12: "9"}
def renumber(text):
    m = re.match(r"(Figure )(\d+)(\.)", text)
    if m and int(m.group(2)) in CAP_MAP:   # caption written with the old number
        text = m.group(1) + CAP_MAP[int(m.group(2))] + m.group(3) + text[m.end():]
        start = m.end()
    else:
        start = 0
    def f(mm):
        n, suf = int(mm.group(2)), mm.group(3) or ""
        if n not in REF_MAP:
            return mm.group(0)
        new = REF_MAP[n]
        return mm.group(1) + (new + suf if n in (5, 10, 11, 12) else new)
    return text[:start] + re.sub(r"(Figure )(\d+)([A-C](?:,[A-C])*)?(?![\d])", f, text[start:])

def set_par(p, new_markup, all_red=False):
    new_markup = renumber(new_markup)
    old = p.text
    tpl = template_rpr(p)
    bold = all(r.bold for r in p.runs if r.text.strip()) and any(r.text.strip() for r in p.runs)
    new, hl = parse_markup(new_markup)
    red = [True] * len(new) if all_red else red_mask(old, new)
    red = [r or h for r, h in zip(red, hl)]
    write_runs(p, new, red, hl, italic_mask(new), tpl, bold=bold or None)

def sub_par(p, pairs):
    t = p.text
    for old, new in pairs:
        plain_old = old
        assert plain_old in t, f"NOT FOUND in paragraph: {plain_old[:80]!r}"
        t = t.replace(plain_old, new, 1)
    set_par(p, t)

def italicize_existing(p):
    """Italicize binomials, Latin phrases and P in runs that are not italic (R3-C14, C24)."""
    for r in list(p.runs):
        if r.italic or not r.text:
            continue
        t = r.text
        ms = list(ital_re.finditer(t))
        if not ms:
            continue
        pieces, last = [], 0
        for m in ms:
            if m.start() > last:
                pieces.append((t[last:m.start()], False))
            pieces.append((m.group(), True))
            last = m.end()
        if last < len(t):
            pieces.append((t[last:], False))
        for txt, it in pieces:
            nr = copy.deepcopy(r._r)
            r._r.addprevious(nr)
            from docx.text.run import Run
            rr = Run(nr, p)
            rr.text = txt
            if it:
                rr.italic = True
        r._r.getparent().remove(r._r)

def insert_after(p, style):
    new_p = copy.deepcopy(p._p)
    for child in list(new_p):
        if child.tag != qn("w:pPr"):
            new_p.remove(child)
    p._p.addnext(new_p)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(new_p, p._parent)
    if style:
        np_.style = style
    return np_

def replace_picture(p, img_path):
    ext = p._p.xpath(".//wp:extent")[0]
    cx = int(ext.get("cx"))
    w, h = Image.open(img_path).size
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    p.add_run().add_picture(str(img_path), width=Emu(cx))

def set_cell(cell, markup, all_red=False):
    p = cell.paragraphs[0]
    for extra in cell.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    set_par(p, markup, all_red=all_red)

# ================================================================= EDITS
d = docx.Document(str(SRC))
P = d.paragraphs  # indices refer to the original document
edited = set()
def E(i, text=None, subs=None, all_red=False):
    if text is not None:
        set_par(P[i], text, all_red=all_red)
    else:
        sub_par(P[i], subs)
    edited.add(i)

# ---- Title (R3-C01, R3-C21)
E(1, "Germplasm-Focused Literature and Ex Situ Conservation of Nine Andean Orphan Crops and Two Comparator Species in Peru: A Bibliometric Analysis, National Genebank Inventory, and Conservation Gap Assessment")

# ---- Abstract (R1-C01, R3-C01, C02c, C10, C21, C22)
E(14, "Andean orphan crops hold nutritional, agronomic, and cultural value, yet it is unclear whether their ex situ conservation in Peru, a center of origin and diversity, matches the scientific attention they receive. We assessed nine Andean orphan crops and two comparator species (Chenopodium quinoa and Salvia hispanica) by combining a bibliometric analysis of the germplasm-focused literature retrieved from Scopus with species-specific search equations without geographic restriction (150 documents, 1989 to July 2026) with a national inventory compiled from a custodian questionnaire and INIA genebank records. The retrieved literature increased from 2019 and concentrated on C. quinoa (52.9% of species records). The inventory comprised 14,694 accessions of 10 species at 11 collection sites in Peru; three organizations held 83.9% of them, and no S. hispanica accessions were reported. Collections reporting genomic and biochemical characterization held at most 8.5% and 18.0% of accessions, and 85.2% of Arracacia xanthorrhiza accessions were held only in the field. Worldwide publication counts and national holdings were positively associated across species (Spearman’s ρ = 0.63, P = 0.040, n = 11; ρ = 0.80, P = 0.010, n = 9 Andean orphan crops), but Lupinus mutabilis, Oxalis tuberosa, and Ullucus tuberosus held proportionally larger collections than their share of publications. Insufficient funding was the main constraint reported by custodians. Priorities are characterizing under-researched collections, verified safety duplication, an interoperable national accession database, and linking ex situ with in situ and on-farm conservation.")

# ---- Introduction
E(22, subs=[("Chia (Salvia hispanica), a species of Mesoamerican origin, was incorporated as a non-Andean comparator to examine the representation of its genetic resources in Peruvian collections [30].",
             "Chia (Salvia hispanica L.), a species of Mesoamerican origin whose cultivation has been extended to new production regions because of its value as a source of ω-3 fatty acids [30], was incorporated as a non-Andean comparator. Chia shares with quinoa a recent rise in scientific and commercial interest but has no history of domestication or traditional conservation in the Andes; its inclusion therefore shows whether publication counts alone are matched by holdings in Peruvian collections, or whether holdings depend on the Andean origin and institutional history of each crop.")])
E(25, subs=[("(i) characterize the scientific literature on the selected species through a bibliometric analysis, identifying research trends, thematic development, and their contributions;",
             "(i) characterize, through a bibliometric analysis, the germplasm-focused literature on the selected species retrieved from Scopus by species-specific search equations, identifying publication trends, thematic structure, and collaboration patterns;"),
            ("This is the first study", "To our knowledge, this is the first study")])

# ---- Methods
E(27, subs=[("bibliometric analysis of scientific production related to nine", "bibliometric analysis of the germplasm-focused literature on nine")])
E(29, subs=[("The search strategies consisted of the scientific name of each species combined with the term “germplasm” (Table 1), with the aim of identifying studies related to the evaluation, conservation, and utilization of genetic resources in Andean crops and underutilized species.",
             "Each equation combined the accepted scientific name of the species with the term “germplasm” (Table 1). The terms were entered without quotation marks, so Scopus combined the genus, the specific epithet, and “germplasm” with the Boolean operator AND rather than searching the binomial as an exact phrase. No geographic restriction was applied; the retrieved records therefore represent the worldwide literature, whereas the accession inventory (Section 2.2) covers collections in Peru. Taxonomic synonyms and earlier names (for example, Lepidium peruvianum for maca and Polymnia sonchifolia or P. edulis for yacón), common names, and Spanish terms were not included in the main equations; their effect on retrieval was evaluated in a sensitivity search [[(Table S8; PENDING: Scopus sensitivity search to be run by the team)]]. The equations were designed to retrieve studies on the evaluation, conservation, and utilization of genetic resources, and the resulting corpus is referred to as the germplasm-focused literature; it is not intended to represent all research on these crops.")])
E(30, subs=[("(title, abstract, and keywords).", "(title, abstract, and keywords). Terms were entered without quotation marks and were therefore combined with AND; no geographic restriction was applied.")])
E(31, "The initial search retrieved 222 records for the eleven species (Figure 1; Table S4). Subject-area filters were then applied through the Scopus results interface, restricting the results to Agricultural and Biological Sciences and Biochemistry, Genetics and Molecular Biology, which removed 16 records (10 of them from the quinoa search) and reduced the dataset to 206 documents. Documents classified as reviews (5 records) were excluded because the analysis focused on original research and experimental studies, leaving 201 records for eligibility assessment through title and abstract screening. The number of records retained for each species at each step is given in Figure 1 and Table S4.")
E(38, subs=[("Screening was completed at 16:45 UTC−5 on the same day; 41 records that did not meet the eligibility criteria were excluded, and 160 species records were retained.",
             "Screening was completed at 16:45 UTC−5 on the same day by two authors (V.-H.B.-C. and F.L.-I.), who assessed each record jointly in a virtual meeting and resolved disagreements by consensus. Forty-eight records that did not meet the eligibility criteria were excluded, including the two records retrieved for Lepidium meyenii (Table S4), and 153 species records were retained. Seven of these exclusions were identified when the screening was re-checked for this revision: because the binomials were not searched as exact phrases, these records had been retrieved although the target species appeared only among the Scopus index keywords, and they did not meet the inclusion criteria (five retrieved for Amaranthus caudatus that addressed other Amaranthus species or no germplasm characterization, one for Arracacia xanthorrhiza, and one for Oxalis tuberosa; reasons for each in Table S9). The other 41 records were excluded because they did not address the germplasm of a study species, did not characterize genetic diversity or report methods for its characterization, conservation, or use (criteria 2–4), or were not original research articles; the number of records excluded for each species is given in Table S4."),
            ("The final database comprised 157 scientific records, which were used for the bibliometric analysis of germplasm conservation, characterization, and utilization in Andean crops and underutilized species [40,41].",
             "The final database comprised 150 documents, which constitute the germplasm-focused corpus analyzed in this study [40,41].")])
E(40, "Figure 1. Flowchart of the identification, screening, eligibility assessment, and deduplication of the records retrieved from Scopus for the 11 study species, with the number of records per species at each step (see also Table S4).")
E(43, subs=[("Responses were obtained from 10 participants (45.5%) who were engaged in activities related to the conservation, characterization, or management of the germplasm of the study species.",
             "Responses were obtained from 10 participants (45.5%) who were engaged in activities related to the conservation, characterization, or management of the germplasm of the study species. One respondent maintained collections only of crops outside the study species, and that response was excluded from the inventory and from the analysis of constraints, which are therefore based on nine respondents. The invitation stated that contributions would be acknowledged in the resulting publication according to the level of contribution, and nine respondents are co-authors of this study; their entries were therefore treated as custodian-reported information, and the constraints described in Section 3.4 are attributed to these respondents. Because fewer than half of the invited custodians responded, the inventory is not exhaustive (Section 4.6).")])
E(44, "The questionnaire responses were complemented with records from SIRGE (https://sirge.inia.gob.pe/index) [34], queried on 7 June 2026, and with INIA germplasm catalogues available in the institutional repository when SIRGE did not report a collection. The two sources were complementary rather than overlapping: all collections of the six organizations represented among the respondents (CIP and five universities) were taken from the questionnaire, whereas all collections of the five INIA experimental stations were taken from SIRGE or INIA catalogues, because no INIA custodian completed the questionnaire. No collection was therefore reported by both sources, and no conflicting counts had to be reconciled. For each collection, the inventory records the species, collection type, number of accessions, characterization approaches, conservation method, year of the information, and source (questionnaire or INIA record; Table 3 and Table S2). An accession was counted as an entry in the custodian’s collection list or in SIRGE, as reported by the holder. Within-institution duplicates could not be identified because accession-level passport data were not available, and duplication between institutions was not assessed (Section 4.6) Two UNTRM respondents reported quinoa collections of 150 and 161 accessions; because the 150 accessions are part of the 161-accession collection, only the latter was counted. Separate entries reported by different UNSAAC respondents (quinoa, 1,000 and 520 accessions; tarwi, 1,500 and 1,200) could not be verified as distinct collections and were retained as reported, so they may partly overlap (Section 4.6). Regeneration status and viability were not recorded. Questionnaire entries were exported from Google Forms to a spreadsheet, checked for internal consistency, and standardized The consolidated inventory was circulated with the manuscript to all responding custodians, who approved their entries without changes; no independent record was available to check the university collections. The consolidated inventory comprised 11 collection sites operated by seven organizations, and a versioned collection-level table with a source flag is provided in Table S2 and in the repository.")
E(46, "The bibliometric analysis was conducted using the bibliometrix v5.4.1 package [42] in R v4.6.1 [43]; its Biblioshiny interface was used for the main data workflow and for productivity and impact indicators. Keyword analyses used the merged author and Scopus index keywords after consolidation: singular and plural forms, common and scientific names of the study species, taxonomic variants (for example, Polymnia sonchifolia for Smallanthus sonchifolius), and equivalent terms (germplasm, plant genetic resources, and genetic resources; genetic variation and genetic variability) were merged, and Scopus indexing tags, higher-rank taxonomic tags, and names of non-target taxa (for example, Solanum tuberosum) were removed (Table S7). The word cloud (50 most frequent terms), trend topics (minimum frequency of five, three terms per year), thematic map (250 terms, minimum cluster frequency equivalent to five occurrences, walktrap clustering, three labels per cluster), and thematic evolution (periods 1989–2010, 2011–2019, 2020–2023, and 2024–2026; minimum term frequency of two) were computed with the corresponding bibliometrix functions; the parameters and code are given in Table S7 and in the repository. Given the size of the corpus, thematic outputs are interpreted as indicative descriptions of the internal structure of the germplasm-focused literature. Country and author co-authorship networks were built with bibliometrix and drawn in R with the igraph and ggraph packages, retaining, as in VOSviewer [44], nodes with a minimum number of documents (five for countries and three for authors); clusters were identified by modularity optimization (Louvain algorithm), and all links among retained nodes are shown. Network sensitivity to the threshold (countries with ≥1, ≥3, and ≥5 documents; authors with ≥1, ≥2, and ≥3 documents) is reported in Table S5. Bibliometric descriptors were also computed for each species (Table S3); a record was considered internationally co-authored when its authors were affiliated with institutions in more than one country.")
p46b = insert_after(P[46], P[46].style)
set_par(p46b, "The association between the number of species records and the number of reported accessions was assessed with Spearman’s rank correlation (ρ) for all 11 species, for the 10 species with reported accessions (excluding Salvia hispanica), and for the nine Andean orphan crops alone (excluding both comparators); for each set, leave-one-out coefficients were computed (Table S6). Because the unit of analysis is the species, these coefficients describe an ecological association and are not interpreted causally. To test the alternative explanation that the same Peruvian institutions carry out both research and conservation, the correlation was recalculated separately for records whose corresponding author was affiliated with a Peruvian institution and for the remaining records. For each species, the share of the 153 species records (three of the 150 documents were retrieved by more than one species search) and the share of the 14,694 reported accessions were calculated, together with their difference in percentage points and the number of accessions per record. Because both shares derive from closed compositions, the gap indicator was defined as the log2 ratio LR = log2[((ai + 0.5)/Σ(a + 0.5)) / ((ri + 0.5)/Σ(r + 0.5))], where ai and ri are the accessions and records of species i, and 0.5 is added so that species with zero counts remain finite. A 95% confidence interval for LR was obtained from 10,000 multinomial resamples of the 153 records, with accessions held fixed because they are a census of the reported holdings. Species were classified as having holdings that exceed publications (interval entirely above zero), publications that exceed holdings (interval entirely below zero), or proportional representation (interval including zero); maca (no records) and chia (no accessions) were reported separately. Residuals from the least-squares regression of log10(accessions) on log10(records + 1) were also calculated for the 10 species with holdings. Characterization and conservation coverage were expressed as the percentage of each species’ accessions held in collections reporting each characterization type (phenotypic, biochemical, or genomic) or conservation modality (seed, field, or in vitro); because these practices were reported per institution and species, all coverage percentages, including phenotypic coverage, are upper bounds of accession-level coverage.", all_red=True)

# ---- Results 3.1
E(48, "3.1. Germplasm-Focused Literature Retrieved for the Study Species")
E(49, "The germplasm-focused literature retrieved for the study species indicates which crops and topics have received attention in studies of genetic resources, the main collaboration patterns, and the gaps that may constrain the characterization, conservation, and use of these crops. Bibliometric descriptors for each species, including active period, main journals, most frequent keywords, and the share of internationally co-authored records, are given in Table S3.")
E(50, subs=[("based on 157 records indexed in Scopus", "based on the 150 retrieved documents")])
E(51, "Since 2019, a sustained increase in publications has been recorded, with 7–11 documents per year and a peak of 20 in 2022, the highest value in the series; the 11 documents recorded for 2026 cover only the period up to the search date (6 July 2026). The increase was not uniform among species: 84.6% of the tarwi records and 63.0% of the quinoa records were published from 2019 onward, compared with 14.3% of the oca records and 25.0% of the mashua and yacón records (Table S3). Citation counts showed a fluctuating pattern, with notable peaks in 2007, 2012, and 2022, and lower values in the most recent years; citations of documents published in 2024–2026 are incomplete because of the short time available for their accumulation, and the decline therefore does not indicate lower impact. These results indicate a recent expansion of the germplasm-focused literature on these crops.")
E(53, "Figure 2. Annual number of documents and citations in the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents). Light blue bars (left axis) show the number of documents published per year; the red line (right axis) shows the total citations received by the documents published in each year. Documents were considered until 6 July 2026, so 2026 is a partial year (dashed bar), and citations of documents published in 2024–2026 (shaded area) are incomplete.")
E(54, "3.1.1. Publication Output and Collaboration Networks")
E(55, "The country co-authorship network (countries with at least five documents; Figure 3) comprised 17 countries connected by 46 links in a single component and grouped into three clusters. The first cluster comprised the United States, Peru, Colombia, Bolivia, Belgium, and Denmark; the second, India, Chile, Italy, Germany, Argentina, Spain, and Mexico; and the third, China, Ecuador, the Netherlands, and Pakistan. The United States (30 documents) and Peru (26) were the largest nodes. All links among the retained countries are shown; the strongest were United States–Bolivia (seven co-authored documents) and United States–Peru (six), followed by Denmark–Peru, Belgium–Bolivia, and Ecuador–Netherlands (three each). Lowering the threshold to three or one document per country enlarged the network to 26 and 43 countries, respectively, with three clusters in the largest component in both cases (Table S5).")
E(56, "Peru was linked with the United States, Denmark, Belgium, Colombia, Germany, Bolivia, and Ecuador, mostly through one to three co-authored documents, whereas the United States connected the South American, European, and Asian groups of the network (Figure 3).")
E(58, "Figure 3. Country collaboration in the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents). (A) Country co-authorship network: nodes are the 17 countries with at least five documents, sized by number of documents and colored by cluster (Louvain algorithm); link width is proportional to the number of co-authored documents, and all links among the retained countries are shown; sensitivity to the threshold is reported in Table S5. (B) Documents by country of the corresponding author for the 20 most productive countries, divided into single-country publications (SCP, turquoise; all authors affiliated with the same country) and multiple-country publications (MCP, red; at least one co-author affiliated with another country).")
E(59, "The proportions of single-country publications (SCP) and multiple-country publications (MCP), assigned by the country of the corresponding author, differed among the main producing countries (Figure 4). In this corpus, Peru and the United States recorded the highest number of documents by corresponding author (16 each), but with opposite collaboration profiles: single-country publications predominated for Peru (12 of 16), whereas internationally co-authored publications predominated for the United States (12 of 16). Colombia, India, and China each accounted for 10 documents, mostly single-country publications, whereas Chile recorded nine documents, six of them multiple-country publications. Mexico ranked next with seven publications, followed by Argentina with six, and Germany and Italy with five documents each. Belgium and Bolivia presented publications under both collaboration modalities; Denmark, the Czech Republic, and Ecuador were represented exclusively by multiple-country publications, whereas Turkey and Egypt recorded only single-country publications (Figure 4).")
E(61, "Figure 4. Documents by country of the corresponding author for the 20 most productive countries in the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents). Bars show the number of documents per country, divided into single-country publications (SCP, turquoise; all authors affiliated with the same country) and multiple-country publications (MCP, red; at least one co-author affiliated with another country).")
E(62, "Fifteen authors had at least three documents (Figure 5). Six of them (Maughan P.J., Jellen E.N., Stevens M.R., Fairbanks D.J., Coleman C.E., and Bonifacio A.) formed the only cluster with more than three members; their publications addressed the genetic characterization of Chenopodium quinoa Willd., Chenopodium pallidicaule, and Amaranthus caudatus, including genetic diversity analyses with SSR and SNP markers, genetic map development, genome sequencing, and the evaluation of breeding populations, together with downy mildew resistance, seed protein characterization, and salinity responses in tolerant quinoa accessions [45–47]. Two pairs worked on quinoa (Bhargava A. and Fuentes F.) and on quinoa in Argentina (Bertero H.D. and Curti R.N.), and five authors had no link to other retained authors, among them Bertin P., whose three documents concerned oca. Network size depended strongly on the threshold: with at least two documents, 96 authors formed 23 components, the largest comprising 29 authors (Figure S1), and without a threshold the 699 authors formed 85 components (Table S5). The sparsity of the network therefore reflects the size and composition of the corpus rather than necessarily the absence of research groups.")
E(64, "Figure 5. Author co-authorship network of the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents), restricted to the 15 authors with at least three documents. Node size is proportional to the number of documents per author, colors identify connected groups, and link width is proportional to the number of co-authored documents. The network at a threshold of two documents is shown in Figure S1.")
E(66, subs=[("primarily in quinoa (Table 2).",
             "primarily in quinoa (Table 2). Because total citations accumulate over time and favor older documents, citations per year are also given in Table 2; on this basis, the most cited document was Seed composition and amino acid profiles for quinoa grown in Washington State (11.6 citations per year).")])
E(67, "Table 2. The ten most cited documents in the germplasm-focused corpus on the 11 study species (Scopus, 1989–2026; n = 150 documents), ranked by total citations. TC, total citations recorded in Scopus at the search date (6 July 2026); TC/year, total citations divided by the number of years since publication (2026 − publication year + 1). TC is cumulative and not normalized by publication year, so older documents are favored; Document, document type.")
E(70, "After consolidation of synonyms and removal of indexing tags and non-target taxa (Table S7), the most frequent keywords (Figure 6) were Chenopodium quinoa (66 occurrences), germplasm (55), genetic diversity (33), genetic variability (26), plant breeding (26), and genetic marker (15). Other frequent terms included Amaranthus caudatus, the Andes, genetics, and population structure (11 each), and Amaranthus, microsatellites, morphology, and seed (10 each). Because the documents were retrieved with the term “germplasm”, its high frequency follows from the sampling frame and is not interpreted as a finding; the remaining terms describe the internal structure of the germplasm-focused literature.")
E(72, "Figure 6. Keywords of the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents) after keyword consolidation with bibliometrix (Table S7). (A) Word cloud of the 50 most frequent keywords; word size is proportional to the number of documents in which each keyword occurs, and colors only aid legibility. (B) Trend topics (minimum frequency of five; three terms per year): points mark the median year of occurrence of each keyword and are sized by its frequency, and lines span the interquartile range.")
E(73, "The trend topics (Figure 7) showed a transition from regional and morphological terms toward molecular approaches and plant breeding. The terms with the earliest median years were Chenopodium (2005), Peru, South America, and Bolivia (2007), followed by morphology (2008) and Oxalis tuberosa (2009).")
E(74, "Amaranthus caudatus, Amaranthus, cultivar, wild population, genetic variability, genetic marker, and the Andes had median years between 2010 and 2012, microsatellites, protein, and phylogeny around 2013, and germplasm and genetic diversity around 2015. From 2016 onward, principal component analysis, genotype, molecular analysis, multivariate analysis, Chenopodium quinoa, and population structure became prominent, and the most recent terms were plant breeding, seed, genetics, genetic structure, grain yield, single nucleotide polymorphism, yield, and molecular marker (median years 2020–2023).")
E(76, subs=[("Trend topics in research on the germplasm of the 11 study species (Scopus, 1989–2026; n = 157 documents), generated with Bibliometrix.",
             "Trend topics in the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents), generated with bibliometrix after keyword consolidation (minimum frequency of five; three terms per year).")])
E(77, "The thematic evolution (Figure 8) was computed for four periods (1989–2010, 2011–2019, 2020–2023, and 2024–2026, with 36, 37, 48, and 29 documents, respectively). Chenopodium quinoa was the largest theme from 2011 onward and, in 1989–2010, belonged to the largest cluster, labeled germplasm, together with genetic diversity. In 1989–2010 this cluster was accompanied by genetic variability, Amaranthus, genetic marker, cultivar, plant breeding, Bolivia, South America, and Ullucus tuberosus; in 2011–2019 quinoa was accompanied by genetic variability, microsatellites, protein, cultivation, genetics, and ISSR; in 2020–2023 by plant breeding, seed, germplasm characterization, edible grain, morphology, and Salvia hispanica; and in 2024–2026 by germplasm, genetic diversity, and single nucleotide polymorphism. Given the small number of documents per period, particularly in the partial period 2024–2026, these patterns are indicative.")
E(79, "Figure 8. Thematic structure of the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents), generated with bibliometrix after keyword consolidation. (A) Thematic evolution across four periods (1989–2010, 2011–2019, 2020–2023, and 2024–2026): each node is a thematic cluster labeled with its most representative keyword; node height is proportional to the relative frequency of its keywords within the period, and line width to the weighted inclusion index between clusters of consecutive periods; each theme has its own color, kept across periods, and each flow takes the color of the theme it originates from. (B) Thematic map (strategic diagram; 250 terms; walktrap clustering; minimum cluster frequency equivalent to five occurrences): each bubble is a keyword cluster labeled with its three most frequent terms, and bubble size is proportional to the number of keyword occurrences in the cluster; clusters are positioned by the rank of their centrality (x axis; strength of links with other themes) and density (y axis; strength of internal links), and dashed lines at the mean ranks divide the map into motor themes (upper right), niche themes (upper left), emerging or declining themes (lower left), and basic themes (lower right).")
E(80, "The thematic map (Figure 9) identified four clusters. Two occupied the motor-theme quadrant: the cluster led by Chenopodium quinoa, germplasm, and genetic diversity, which was also the largest and most central, and the cluster of genetic marker, genetics, and seed. The clusters of Amaranthus caudatus and Amaranthus and of morphology and yield had the lowest centrality and density and were located among emerging or declining themes. No cluster associated with Andean roots and tubers reached the minimum frequency required to appear on the map.")
E(82, "Figure 9. Thematic map (strategic diagram) of the germplasm-focused literature on the 11 study species (Scopus, 1989–2026; n = 150 documents), generated with bibliometrix after keyword consolidation (250 terms; walktrap clustering; minimum cluster frequency equivalent to five occurrences). Each bubble is a keyword cluster labeled with its three most frequent terms, and bubble size is proportional to the number of keyword occurrences in the cluster. Clusters are positioned by the rank of their centrality (x axis; strength of links with other themes) and density (y axis; strength of internal links); dashed lines at the mean ranks divide the map into motor themes (upper right), niche themes (upper left), emerging or declining themes (lower left), and basic themes (lower right).")

# ---- Results 3.2
E(85, subs=[("were reported across 11 collection sites, operated by seven organizations; five of the 11 sites are INIA experimental stations, located in eight departments of Peru: Cusco, Puno, Lima, Cajamarca, Junín, Amazonas, Ayacucho, and Arequipa (Figure 10).",
             "were reported across 11 collection sites in eight departments of Peru (Cusco, Puno, Lima, Cajamarca, Junín, Amazonas, Ayacucho, and Arequipa), operated by seven organizations; five of these sites are experimental stations of a single institution, INIA (Figure 10)."),
            (" The five INIA experimental stations belong to a single institution.", "")])
E(89, subs=[("Geographical distribution of the 14,694 ex situ accessions of 10 of the 11 study species held at 11 collection sites in seven organizations conserved in eight departments of Peru.",
             "Location of the 11 collection sites (seven organizations, eight departments of Peru) holding the 14,694 ex situ accessions of 10 of the 11 study species. The map shows where accessions are held, not their geographical provenance.")])
E(90, subs=[("Smallanthus sonchifolius.", "Smallanthus sonchifolius. The combination of modalities at a site indicates that more than one maintenance method is used, but not that the same accessions are duplicated at a separate location.")])
E(92, subs=[("the date of the information, and the data source (INIA SIRGE records; custodian questionnaire).",
             "the date of the information, and the data source (INIA SIRGE records or catalogues; custodian questionnaire). The collection-level table with a source flag is provided in Table S2.")])

# ---- Results 3.3
E(94, "3.3. Publication Counts Versus Reported Holdings: A Gap Assessment")
E(95, "To examine whether reported holdings are associated with publication counts, the number of species records (n = 153, because three of the 150 documents were retrieved by more than one species search) was compared with the number of reported accessions for each of the 11 species (Figure 11A,B). The two variables were positively associated across all 11 species (Spearman ρ = 0.63, P = 0.040), across the 10 species with holdings (ρ = 0.86, P = 0.002, excluding Salvia hispanica), and across the nine Andean orphan crops alone (ρ = 0.80, P = 0.010). Leave-one-out analysis showed that the 11-species coefficient depended on quinoa, whose removal reduced it to ρ = 0.50 (P = 0.14), whereas the 10-species and nine-species coefficients remained significant after removing any single species (ρ = 0.80–0.93 and 0.71–0.90, respectively; Table S6). Across the nine Andean orphan crops, accessions were associated with records led by non-Peruvian corresponding authors (ρ = 0.80, P = 0.010) but not with the 10 records led by Peruvian corresponding authors (ρ = 0.35, P = 0.36), and the share of Peruvian-led records was unrelated to the share of accessions (ρ = −0.18, P = 0.67; Table S6). Crops with more publications therefore tend to have larger collections in Peru, but this ecological association does not imply that holdings follow publications.")
E(97, "Figure 11. Publication counts versus reported holdings for the 11 study species. (A) Share (%) of species-specific Scopus records (blue; worldwide; n = 153 species records, because three of the 150 documents were retrieved by more than one species search) and of ex situ accessions reported in Peru (green; n = 14,694). (B) Relationship between the number of records (x axis, log10[x + 1] scale) and the number of accessions (y axis, log10 scale) for the 10 species with reported accessions; the dashed line is the least-squares fit. Spearman ρ = 0.86, P = 0.002 (n = 10); nine Andean orphan crops, ρ = 0.80, P = 0.010 (n = 9); all 11 species, ρ = 0.63, P = 0.040 (n = 11). (C) log2 ratio of the share of accessions to the share of records with 95% bootstrap confidence intervals for the nine species with both records and accessions; filled symbols mark intervals that exclude zero. *Chia (Salvia hispanica), a non-Andean comparator, has records but no reported accessions and is not plotted in B or C; maca has accessions but no retrieved records and is not plotted in C. Sources: Scopus (search of 6 July 2026), custodian questionnaire, and INIA SIRGE records.")
E(98, "The association masked deviations from proportional representation (Figure 11C; Table 4). Chenopodium quinoa accounted for 52.9% of the records but 28.5% of the accessions (−24.4 percentage points; log2 ratio −0.85, 95% CI −1.05 to −0.62) and was the only species whose publications exceeded its holdings. Lupinus mutabilis (22.8% of accessions vs. 8.5% of records; log2 ratio 1.42, 95% CI 0.81 to 2.27), Oxalis tuberosa (14.6% vs. 4.6%; 1.63, 0.89 to 2.73), and Ullucus tuberosus (6.8% vs. 3.3%; 0.97, 0.04 to 2.84) held proportionally larger collections than their share of publications, with 257, 307, and 200 accessions per record, compared with 52 for quinoa. For kiwicha, cañihua, mashua, yacón, and arracacha, the confidence intervals included zero, so their holdings were proportional to their publications within the uncertainty allowed by the small number of records. No germplasm-focused original research article on Lepidium meyenii was retrieved under this protocol, although 178 accessions were held at two organizations, and Salvia hispanica had eight records but no reported accessions. Residuals from the log–log relation identified the same species: tarwi and oca lay furthest above the fitted line, and arracacha and yacón furthest below (Table 4).")
E(99, subs=[("Phenotypic characterization was reported for 98.7% of the accessions,", "Phenotypic characterization was reported for collections holding 98.7% of the accessions,"),
            ("these percentages are upper bounds of accession-level coverage.", "all these percentages, including the phenotypic figure, are upper bounds of accession-level coverage.")])
E(100, subs=[("Overall, 49.9% of accessions were maintained under two or more modalities,", "Overall, 49.9% of accessions were held in collections that use two or more conservation modalities at the same site,"),
             ("but 85.2% of arracacha accessions were maintained in the field only, as were 41.3% of cañihua accessions.",
              "but 85.2% of arracacha accessions were maintained in the field only, as were 41.3% of cañihua accessions. The use of several modalities at a site does not amount to safety duplication, which requires the same accessions to be stored at a separate location; safety duplication was not recorded by the questionnaire.")])
E(101, "Table 4. Publication counts and reported holdings for the 11 study species. Records, species-specific Scopus records (n = 153; worldwide); Accessions, accessions reported in Peru (n = 14,694); Organizations, number of holding organizations. Genomic, Biochemical, and Field-only, percentage of accessions held in collections reporting genomic or biochemical characterization or maintained in the field only (upper bounds). Gap indicator: difference between the share of accessions and the share of records (percentage points, pp); log2 ratio of the share of accessions to the share of records (0.5 added to all counts), with 95% confidence interval from 10,000 multinomial resamples of the records; and category, defined as holdings exceed publications (interval above zero), publications exceed holdings (interval below zero), or proportional (interval includes zero).")
E(103, subs=[("Nine custodians answered the questions on limitations and exchange (Figure 12).",
              "The questions on limitations and exchange (Figure 12) were analyzed for the nine respondents who held collections of the study species; the tenth respondent maintained only crops outside the study species and was excluded (Section 2.2). As reported by these custodians,"),
             ("Insufficient financial resources were the most", "insufficient financial resources were the most"),
             ("(5; two labels used by respondents were merged)", "(5; the labels “Inadequate infrastructure” and “Lack of adequate infrastructure” used in the responses were merged)")])
E(105, subs=[("(B) Number of custodians willing to exchange germplasm.", "(B) Number of custodians willing to exchange germplasm. The labels “Inadequate infrastructure” and “Lack of adequate infrastructure” were merged.")])

# ---- Discussion
E(108, subs=[("By combining 157 Scopus indexed publications,", "By combining 150 germplasm-focused documents retrieved from Scopus,"),
             ("this study shows that research and conservation efforts are broadly associated across species but diverge for several crops,",
              "this study shows that worldwide publication counts and national holdings are broadly associated across species but diverge for several crops,")])
E(109, "4.1. Trends in the Germplasm-Focused Literature")
E(110, subs=[("Research on the germplasm of the study species has expanded markedly since 2019", "The germplasm-focused literature on the study species has expanded markedly since 2019"),
             ("This pattern suggests that national research capacity is well established, but that international partnerships have been an important route",
              "This pattern suggests that Peruvian groups publish mainly through national teams, whereas international partnerships have been an important route")])
E(111, subs=[("The most structured research group in the dataset therefore worked on grain crops, and none of the root and tuber species formed a comparable collaboration cluster. The predominance of quinoa reflects not only its international expansion but also the lack of sustained research groups for root and tuber crops such as mashua, olluco, arracacha, and yacón, and for maca, which together accounted for about 12% of the species records despite their agricultural and nutritional relevance [10,32,33,49,50].",
              "The most connected group of authors in the corpus therefore worked on grain crops, and none of the root and tuber species formed a comparable collaboration cluster in this corpus; authors working on Andean tubers, such as those of the oca literature, appeared as isolated nodes at the threshold of three documents. Because the network becomes highly fragmented at lower thresholds (Table S5), this pattern describes the structure of the retrieved literature rather than the absence of research groups for root and tuber crops such as mashua, olluco, arracacha, and yacón, which together with maca accounted for about 12% of the species records despite their agricultural and nutritional relevance [10,32,33,49,50].")])
E(112, "4.2. Thematic Structure of the Germplasm-Focused Literature")
E(113, "Because the corpus was retrieved with the term “germplasm”, the predominance of germplasm among the keywords (Figure 6) reflects the sampling frame rather than the orientation of research on these crops. Within this germplasm-focused literature, terms such as genetic diversity, genetic variability, genetic marker, and population structure indicate that collections have been used mainly as a source of material for diversity studies [57,58], and the co-occurrence of morphology, genotype, protein, and yield shows that phenotypic and agronomic characterization remained a parallel line of work. Among species names, only C. quinoa and A. caudatus were among the most frequent keywords, which again reflects the unequal attention received by the study species within the corpus.")
E(114, subs=[("The thematic evolution traced a shift", "Within the corpus, the thematic evolution traced a shift"),
             ("into crop evaluation [35,68,69].", "into crop evaluation [35,68,69]. Given the small number of documents per period, these temporal patterns are indicative.")])
E(115, "Quinoa was the largest theme, or part of the largest theme, in all four periods (Figure 8), reflecting its nutritional properties, environmental adaptability, and relevance to food security [15,27,29]. Studies addressing saponin content and accession identity illustrate the breadth of this research [66,70]. In the thematic map (Figure 9), the quinoa, germplasm, and genetic diversity cluster was the largest and most central theme, together with the genetic marker cluster, whereas the morphology and yield cluster and the amaranth cluster had low centrality, and no cluster associated with Andean roots and tubers reached the minimum frequency required to appear. This configuration suggests that, within the germplasm-focused literature, research on Andean tubers has remained peripheral. The motor themes, which combine molecular markers, genetics, and seed traits, indicate a growing orientation toward the use of germplasm rather than its description alone.")
E(116, subs=[("and the inventory shows the consequence at the collection level:", "and the inventory shows a parallel pattern at the collection level:")])
E(120, subs=[("Because storage conditions, viability records, and safety duplication were not documented, the presence of several conservation modalities cannot be taken as evidence of collection security.",
              "Because storage conditions, viability records, and safety duplication were not documented, the use of several conservation modalities at a site cannot be taken as evidence of collection security: safety duplication requires the same accessions to be stored at a separate location, ideally under a different institution, and its extent in Peruvian collections remains to be verified.")])
E(122, "4.4. Publication–Holding Gaps and Institutional Constraints")
E(123, "The positive association between publication counts and accession numbers indicates that species with more germplasm-focused publications tend to have larger collections in Peru (Figure 11), but it is an ecological association across 11 species and does not show that conservation follows research. The association persisted among the nine Andean orphan crops and after removing any single species from that set, although the all-species coefficient depended on quinoa, and it was related to records led by non-Peruvian rather than Peruvian corresponding authors. This result does not support the explanation that the same Peruvian institutions lead both research and conservation; both variables may instead reflect the long-standing international interest in a few Andean crops, although the small number of Peruvian-led records limits this test. The deviations from proportionality are more informative than the overall correlation. Quinoa was overrepresented in the literature relative to its collections, whereas tarwi, oca, and olluco held proportionally larger collections than their publications, and the intervals for the remaining species were too wide to establish a deviation. These collections represent an underused resource for characterization and breeding [10,11,14]. A similar imbalance between research attention and ex situ representation has been reported for underutilized crops in Latin America [75]. Maca showed a different situation: its accessions are conserved, but no germplasm-focused original research article was retrieved under this protocol, a result that depends on the search equation and screening criteria (Section 4.6), and most of its accessions had no reported characterization. In Peru, the conservation of native crops has not always led to sustained research or breeding, and participatory breeding initiatives in the highlands have emphasized combining productivity improvement with the maintenance of genetic diversity while addressing the financial and institutional constraints that limit their continuity [76].")
E(124, subs=[("[21]These constraints", "[21]. These constraints"),
             ("Insufficient funding was cited by eight of the nine respondents,", "Insufficient funding was cited by eight of the nine responding custodians,")])
E(126, subs=[("The first is to characterize the tarwi and oca collections, whose holdings are large relative to their research output, and the kiwicha collections, which lack genomic and biochemical data.",
              "The first is to characterize the tarwi and oca collections, whose share of holdings exceeds their share of publications and for which genomic characterization was reported for none and less than 1% of accessions, respectively, and the kiwicha collections, which lack genomic and biochemical data."),
             ("The second priority is safety duplication for collections that depend on a single conservation modality. For arracacha, a vegetatively propagated species maintained mostly in the field,",
              "The second priority is verified safety duplication, that is, storage of the same accessions at a separate site, for collections that depend on a single conservation modality. For arracacha, a vegetatively propagated species with 85.2% of its accessions maintained only in the field,"),
             ("whereas for cañihua and quinoa, long term seed storage", "whereas for cañihua (41.3% of accessions in the field only) and quinoa (33.5%), long term seed storage"),
             ("Maca, held by only two organizations and largely uncharacterized,", "Maca, held by only two organizations and with 88.2% of its accessions lacking reported characterization,")])
E(128, "4.6. Limitations")
E(129, "This study provides an exploratory assessment of the germplasm-focused literature and germplasm collections of the study species in Peru, and several limitations should be acknowledged. The bibliometric analysis relied exclusively on Scopus, and the search equations combined each accepted binomial with the term “germplasm”, without synonyms, common names, or Spanish terms; subject-area filters excluded categories such as nutrition, food science, and pharmacology, and reviews were removed. The corpus therefore represents a filtered subset of the literature on these crops, half of it concerning quinoa, and species-level comparisons, particularly the absence of retrieved articles on maca, are properties of this protocol [[(PENDING: summarize the result of the sensitivity search, Table S8)]]. Publication counts are worldwide, whereas holdings refer to Peru. Germplasm information was obtained from the main institutions responsible for conserving plant genetic resources in the country, although additional collections may be maintained by universities, non-governmental organizations, private foundations, or other entities whose information was not documented or made available during the study period. The extent of duplication among collections could not be established because standardized accession information and an integrated national database for cross institutional comparisons were unavailable. The institutional inventory was based on responses from 10 of the 22 invited custodians (45.5%), nine of whom are co-authors of this study; their responses were taken as reported, so the constraints described in Section 3.4 represent the views of these respondents and may not apply to non-responding institutions. Accession counts do not quantify genetic diversity or account for redundancy, provenance, and genetic differentiation, and characterization approaches were documented per species and institution rather than per accession. Finally, the association between publications and holdings was estimated across 11 species and should be interpreted as descriptive.")
h47 = insert_after(P[129], P[128].style)
set_par(h47, "4.7. Perspectives", all_red=True)
E(130, subs=[("Despite these limitations, this study integrates scientific production with institutional information",
              "This study integrates the germplasm-focused literature with institutional information")])

E(127, subs=[("This fragmentation hinders duplicate identification, the assessment of geographical coverage, and the planning of new collecting activities.",
              "This fragmentation hinders duplicate identification, the assessment of geographical coverage, and the planning of new collecting activities. The overlapping entries reported in this study illustrate the problem: one quinoa collection was reported twice by different respondents of the same university, and the separate entries of another could not be verified as distinct (Section 2.2). Accession-level passport data with unique identifiers, together with molecular fingerprinting of accessions, would allow such redundancy to be detected directly rather than inferred from custodian reports.")])

# ---- Conclusions
E(132, "The germplasm-focused literature retrieved for the nine Andean orphan crops and two comparator species has expanded since 2019 but remains concentrated on Chenopodium quinoa, while Andean roots and tubers occupy a peripheral position in its collaboration and thematic structure. Peruvian ex situ collections hold 14,694 accessions of 10 of the 11 study species, concentrated in a few institutions: three organizations held 83.9% of the accessions, making the national holdings of several species dependent on the continuity of a few custodians. Phenotypic characterization was reported for nearly all collections, whereas collections reporting genomic and biochemical characterization held at most 8.5% and 18.0% of accessions, Arracacia xanthorrhiza depended almost entirely on field collections, and insufficient funding was the main constraint reported by the responding custodians. Worldwide publication counts and national holdings were positively associated across species, but C. quinoa was overrepresented in publications relative to its collections, and Lupinus mutabilis, Oxalis tuberosa, and Ullucus tuberosus held proportionally larger collections than their share of publications. These results point to four priorities: characterizing under-researched collections; establishing verified safety duplication for collections that depend on a single conservation modality; integrating accession information in an interoperable national platform; and linking ex situ collections with in situ and on-farm conservation, all of which require sustained funding. To our knowledge, this is the first assessment of this kind for these crops in Peru, and it provides a baseline for monitoring whether publications and holdings become better aligned across species.")

# ---- Back matter
E(133, "Supplementary Materials: The following supporting information can be downloaded at: https://www.mdpi.com/article/doi/s1, File S1: Structured questionnaire administered to germplasm custodians (Spanish original and English translation), with a table mapping each question to the derived variable and analysis; Table S1: Institutions responsible for the conservation of plant genetic resources and their geographic region (personal names and contact details removed); Table S2: Collection-level inventory with data source (questionnaire or INIA record) and date of the information; Table S3: Bibliometric descriptors per species; Table S4: Records retained per species at each step of the search and screening; Table S5: Sensitivity of the co-authorship networks to the node threshold; Table S6: Spearman correlations, leave-one-out analysis, and comparison of Peruvian-led and non-Peruvian-led records; Table S7: Keyword analysis parameters, synonym list, and removed terms; Table S8: Sensitivity searches with synonyms, common names, and Spanish terms [[(PENDING)]]; Table S9: Records excluded after re-screening against the inclusion criteria and reasons; Figure S1: Author co-authorship network at a threshold of two documents.")
E(136, "Data Availability Statement: The bibliographic dataset, the collection-level inventory with source flags, and the analysis code are publicly available in the GitHub repository https://github.com/Vyxugo/Germplasm-Banks [[(PENDING: release tag or commit and access date)]]. Institution-level questionnaire responses are provided in aggregated form in Table S2; the raw responses are available from the corresponding author upon reasonable request, subject to the consent of the responding custodians.")

# Author contributions: custodians who supplied collection data are credited under Resources (CRediT)
E(134, subs=[("resources, J.L.M.-Q. and F.L.-I.;", "resources, I.M., G.D.L.C., A.A.-C., M.C.B.-Z., C.J.-A., M.R.E.V.-V., A.M.H.M.S., J.A.C.-A., J.L.M.-Q. and F.L.-I.;"),
             ("project administration, I.M., G.D.L.C., A.A.-C., M.C.B.-Z., C.J.-A., M.R.E.V.-V., A.M.H.M.S., J.A.C.-A., J.L.M.-Q. and F.L.-I.;", "project administration, J.L.M.-Q. and F.L.-I.;")])

# Reference 34: access date (R3-C25)
refs = [p for p in P if p.style.name == "MDPI_8.1_references"]
r34 = refs[33]
idx34 = P.index(r34) if r34 in P else None
set_par(r34, r34.text.rstrip() + " (accessed on 7 June 2026).")
edited.add(P.index(r34))

# ================================================================= TABLES
T1, T2, T3, T4 = d.tables[1], d.tables[2], d.tables[3], d.tables[4]
auth = {"Amaranthus caudatus": "L.", "Arracacia xanthorrhiza": "Bancr.",
        "Chenopodium pallidicaule": "Aellen", "Chenopodium quinoa": "Willd.",
        "Lepidium meyenii": "Walp.", "Lupinus mutabilis": "Sweet", "Oxalis tuberosa": "Molina",
        "Salvia hispanica": "L.", "Smallanthus sonchifolius": "(Poepp.) H.Rob.",
        "Tropaeolum tuberosum": "Ruiz & Pav.", "Ullucus tuberosus": "Caldas"}
for row in T1.rows[1:]:
    c = row.cells[0]; name = c.text.strip()
    if name in auth:
        set_cell(c, f"{name} {auth[name]}")

tcy = ["7.7", "7.6", "3.7", "5.7", "4.8", "5.9", "5.9", "11.6", "4.8", "4.5"]
set_cell(T2.rows[0].cells[4], "TC (TC/year)")
for row, v in zip(T2.rows[1:], tcy):
    c = row.cells[4]; set_cell(c, f"{c.text.strip()} ({v})")

t4 = [
    ("Quinoa (Chenopodium quinoa)",       "81 (52.9)", "4,194 (28.5)", "6", "10", "20.3", "33.5", "−24.4 pp; −0.85 (−1.05 to −0.62); publications exceed holdings"),
    ("Kiwicha (Amaranthus caudatus)",     "22 (14.4)", "2,003 (13.6)", "4", "0", "0", "0", "−0.7 pp; −0.06 (−0.54 to 0.58); proportional"),
    ("Tarwi (Lupinus mutabilis)",         "13 (8.5)",  "3,344 (22.8)", "5", "0", "13.5", "0.1", "14.3 pp; 1.42 (0.81 to 2.27); holdings exceed publications"),
    ("Oca (Oxalis tuberosa)",             "7 (4.6)",   "2,152 (14.6)", "5", "0.5", "40.9", "14.9", "10.1 pp; 1.63 (0.89 to 2.73); holdings exceed publications"),
    ("Olluco (Ullucus tuberosus)",        "5 (3.3)",   "998 (6.8)",    "5", "54.9", "1", "24.8", "3.5 pp; 0.97 (0.04 to 2.84); holdings exceed publications"),
    ("Cañihua (Chenopodium pallidicaule)","4 (2.6)",   "613 (4.2)",    "3", "0", "57.1", "41.3", "1.6 pp; 0.56 (−0.36 to 2.14); proportional"),
    ("Mashua (Tropaeolum tuberosum)",     "4 (2.6)",   "610 (4.2)",    "5", "35.4", "1.6", "26.2", "1.5 pp; 0.55 (−0.37 to 2.13); proportional"),
    ("Yacón (Smallanthus sonchifolius)",  "4 (2.6)",   "318 (2.2)",    "4", "18.2", "18.2", "14.5", "−0.5 pp; −0.39 (−1.31 to 1.20); proportional"),
    ("Arracacha (Arracacia xanthorrhiza)","5 (3.3)",   "284 (1.9)",    "3", "0", "14.8", "85.2", "−1.3 pp; −0.84 (−1.78 to 1.03); proportional"),
    ("Maca (Lepidium meyenii)",           "0 (0)",     "178 (1.2)",    "2", "0", "0", "0", "1.2 pp; holdings without retrieved records; 88.2% of accessions without reported characterization"),
    ("Chia (Salvia hispanica)",           "8 (5.2)",   "0 (0)",        "0", "–", "–", "–", "−5.2 pp; no reported holdings (non-Andean comparator)"),
    ("Total",                             "153 (100)", "14,694 (100)", "7 (42 species–organization pairs)", "8.5", "18", "18.2", ""),
]
hdr = ["Species", "Records, n (%)", "Accessions, n (%)", "Organizations (n)", "Genomic (% acc.)",
       "Biochemical (% acc.)", "Field-only (% acc.)", "Gap indicator: difference; log2 ratio (95% CI); category"]
for c, h in zip(T4.rows[0].cells, hdr):
    set_cell(c, h)
for row, vals in zip(T4.rows[1:], t4):
    for c, v in zip(row.cells, vals):
        set_cell(c, v)

# ================================================================= FIGURES
FIN = FIG / "figuras_finales"
figs = {39: "Figure-1.png", 52: "Figure-2.png", 57: "Figure-3.png", 63: "Figure-4.png",
        71: "Figure-5.png", 78: "Figure-6.png", 96: "Figure-8.png"}
for i, f in figs.items():
    replace_picture(P[i], FIN / f)

# ================================================================= renumber remaining references
for i, p in enumerate(P):
    if i not in edited and re.search(r"Figure \d", p.text):
        set_par(p, p.text); edited.add(i)
        print("renumbered paragraph", i)
# merged figures: old Fig. 4 (P60-61), old Fig. 7 (P75-76), old Fig. 9 (P81-82) are now panels B
DELETE = [60, 61, 75, 76, 81, 82]

# ================================================================= italics pass
for i, p in enumerate(P):
    if i >= 13 and i not in edited:
        italicize_existing(p)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                italicize_existing(p)

# ---- dump of edits for syncing with the Google Doc (does not change the docx)
import json as _json
from docx.enum.text import WD_COLOR_INDEX as _HL
def _runs(p):
    return [(r.text, bool(r.italic), r.font.highlight_color == _HL.YELLOW) for r in p.runs]
_dump = {"edited": {i: _runs(P[i]) for i in sorted(edited)},
         "inserted": [{"after": 46, "style": "body", "runs": _runs(p46b)},
                      {"after": 129, "style": "heading", "runs": _runs(h47)}],
         "deleted": DELETE,
         "tables_new": [[[c.text for c in row.cells] for row in t.rows] for t in d.tables]}
_json.dump(_dump, open(FIG / "sync_edits.json", "w", encoding="utf-8"), ensure_ascii=False)

for i in DELETE:
    P[i]._p.getparent().remove(P[i]._p)
d.save(str(OUT))
print("saved", OUT)
