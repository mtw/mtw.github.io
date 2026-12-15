Where a gapmer binds decides whether it works
#############################################

:date: 2027-01-14
:status: draft
:tags: RNA structure prediction; ViennaRNA; antisense oligonucleotides; tools
:category: insight
:section: guides
:bridge: rna
:slug: gapmer-target-accessibility
:feedback: guide
:title: ASO design: target accessibility and the gapmer hit rate
:summary: On 15,194 gapmer antisense oligonucleotides from fourteen industrial screens, the quarter of target sites that are open in the folded transcript reach 70 per cent knockdown twice as often as the closed quarter, and 90 per cent knockdown nearly four times as often. The effect is independent of GC content. On 2,779 siRNAs measured the same way it almost vanishes, which is what the enzymology predicts, since RNase H has no helicase and RISC does.
:description: Target site accessibility nearly doubles the gapmer hit rate across 15,194 measured ASOs, independently of GC content. The same calculation barely helps siRNA.

.. role:: link-flat(link)
  :class: m-flat m-text

Every antisense programme starts with a list of candidate sequences and a budget for how
many of them can be made and tested. The list is usually ranked on properties of the
oligonucleotide, i.e. length, GC content, motif filters, melting temperature, specificity
against the transcriptome. The target appears in that ranking as a string of letters to be
matched.

An mRNA is not a string of letters. It is a folded molecule, and a gapmer has to find its
twenty-nucleotide site inside that structure. Whether the site is open or buried in a helix
is a property of the transcript, and it is computable before anything is synthesised.

The question is what that calculation is worth in practice. The answer below comes from
15,194 gapmers with measured knockdown. It is larger than I expected.

The measurement
---------------

`ASO Atlas 2.0 <https://doi.org/10.57967/hf/8687>`_ collects 174,459 patent-reported ASO
experiments, extracted from Ionis patent applications and released under CC BY 4.0 by
`Hill et al. <https://doi.org/10.1016/j.omtn.2026.103004>`_
(*Mol Ther Nucleic Acids* 37:103004, 2026). It is the first public resource of this kind at
this scale, which makes the question answerable outside a company.

The difficulty with pooled data of this sort is that a comparison across screens mostly
measures the screens. Cell line, dose, transfection method and readout all move knockdown
more than any sequence feature does. I therefore used only the subset in which the target
gene, the cell line and the dose are all fixed, which leaves fourteen screens and 15,194
oligonucleotides whose sites could be located unambiguously on the mature transcript.
Accessibility for every site was computed with
:link-flat:`RNAplfold <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` from the
:link-flat:`ViennaRNA Package <{filename}/glossary.rst#viennarna>`, over the full-length
reference transcript rather than a window around the site, since a transcript cut near the
site reports an opening probability that belongs to the cut and not to the molecule.

Every number below is the probability that the entire target site is unpaired at once, in
the thermodynamic ensemble of the whole transcript.

What the open sites deliver
---------------------------

Sorting all 15,194 sites by accessibility and comparing the least accessible quarter with
the most accessible quarter:

.. code-block:: text

                                 mean knockdown   reach 70 %   reach 80 %   reach 90 %
   least accessible quarter              36.5 %       13.7 %        6.7 %        2.2 %
   most accessible quarter               50.0 %       27.0 %       18.1 %        8.7 %
                                        +13.5 pp        1.97x        2.72x        3.87x

An oligonucleotide drawn from the open quarter of a transcript reaches 70 per cent knockdown
about twice as often as one drawn from the closed quarter. At 90 per cent knockdown, the
level a development candidate is usually expected to clear, the ratio is close to four.

For a programme that synthesises a few hundred candidates, that is the difference between
finding several molecules worth advancing and finding one.

Why this is not the GC effect in disguise
-----------------------------------------

Accessibility correlates with GC content, strongly and unavoidably, because GC-rich regions
pair more. Any claim that structure matters has to survive holding composition constant.
Many do not.

This one does, because for gapmers GC content turns out to carry almost no information about
efficacy on its own. Within these screens the rank correlation between GC content and
knockdown is −0.02. Holding GC constant therefore does not weaken the accessibility effect.
It slightly strengthens it:

.. code-block:: text

                                            gapmers (n = 15,194)   siRNAs (n = 2,779)
   rank correlation, efficacy vs accessibility          +0.21               +0.24
   same, with GC content held constant                  +0.22               +0.08
   rank correlation, efficacy vs GC content             -0.02               -0.30
   screens or transcripts with a positive effect        14 of 14            33 of 35

The siRNA column is the control, computed the same way on 2,779 siRNAs with measured
knockdown from the `Huesken et al. <https://doi.org/10.1038/nbt1118>`_ library
(*Nat Biotechnol* 23:995–1001, 2005) and related sets. There, accessibility looks similar
until composition is held constant, at which point most of the signal proves to have been
GC content wearing a structural costume. The practical gain for siRNA is a hit rate moving
from 59 to 65 per cent, which is a refinement.

For gapmers the same test leaves the effect intact. Binned by GC content and comparing the
open half against the closed half inside each bin, the open half still reaches 70 per cent
knockdown 1.37 times as often and 80 per cent knockdown 1.69 times as often.

The reason the two modalities differ
------------------------------------

The contrast follows from how the two mechanisms open their target.

RISC is a ribonucleoprotein with helicase activity. A loaded siRNA arrives with machinery
capable of invading a moderately structured site, so the thermodynamic cost of opening that
site is paid, in part, by the complex. Accessibility remains a correction rather than a
gate.

RNase H1 brings nothing comparable. A gapmer has to hybridise on its own before the enzyme
has a substrate to cleave, which makes the opening cost of the site a direct charge against
hybridisation. A site that is closed at equilibrium is closed to the oligonucleotide.

The data show the difference exactly where the enzymology says it should be, on two
independent datasets assembled by different people for different purposes. That agreement
is the part I find persuasive, more than any single correlation.

The individual programmes
-------------------------

Per screen, with the rank correlation between accessibility and knockdown, and the mean
knockdown of the least and most accessible quarter of sites:

.. code-block:: text

   target     n      rho     least accessible -> most accessible
   HTT      322   +0.50          18.3 %  ->  47.4 %
   FOXP3    624   +0.41          11.0 %  ->  50.9 %
   ATXN1  1,025   +0.39          36.1 %  ->  67.8 %
   YAP1   1,109   +0.35          36.3 %  ->  67.3 %
   PMP22    358   +0.33          31.8 %  ->  60.2 %
   KCNT1    360   +0.28          51.8 %  ->  68.4 %
   PRNP     953   +0.23          37.5 %  ->  57.3 %
   IRF4   1,294   +0.26          36.0 %  ->  51.5 %
   ANGPTL3 2,474  -0.05          37.2 %  ->  33.8 %

Huntingtin, ataxin-1, PMP22 and the prion protein are all targets of real antisense
programmes, and in each the open quarter of the transcript outperforms the closed quarter by
twenty to thirty percentage points of knockdown.

ANGPTL3 is the one screen that runs the other way. It is also the only one in which GC
content correlates positively with knockdown. Something in that screen behaves unlike the
other thirteen. I have not established what, and a result that holds in thirteen of fourteen
cases is more useful stated with its exception than without it.

What would make this wrong
--------------------------

The data are patent-reported, which means selective disclosure is possible and the exact
assay conditions behind a table are not always recoverable. Knockdown is a single-dose
measurement rather than a potency, so an oligonucleotide that looks weak may be weak at that
dose only. Chemistry varies within some screens, and while the gapmer architecture is fixed,
the modification pattern is not always identical across a table.

The calculation has limits of its own. The transcript is folded at equilibrium at 37 °C,
whereas a real mRNA folds as it is transcribed and is bound by proteins that no energy model
contains. The hybridisation itself is DNA:RNA, and the
:link-flat:`nearest neighbour <{filename}/glossary.rst#nearest-neighbour>` parameters are for
RNA:RNA, so the opening cost on the target side is on firmer ground than any absolute
affinity would be. Accessibility is also a property of the parameters used to compute it,
which is why I repeated the whole analysis across seven combinations of window and base pair
span, from 70 up to 600 nucleotides. The correlation moved by 0.016 and the doubling at 70
per cent knockdown held in every one.

None of this makes accessibility a sufficient screen. Specificity, chemistry, delivery and
tolerability decide whether a molecule becomes a drug, and no folding calculation speaks to
any of them. What it does is remove, before synthesis, a class of candidate that was never
going to work for a reason that was knowable in advance.

What it changes about a candidate list
--------------------------------------

The two screens are close to independent, which is the practical point. Composition filters
and structural accessibility remove different molecules, so applying one is not a substitute
for applying the other. In the siRNA set only two of the twenty most accessible sites
survived a conventional composition filter.

The order that follows is to compute accessibility on the full-length transcript first, then
apply the composition and specificity rules to that ranking, rather than ranking on
composition and hoping the structure cooperates. For a GC-rich target, where the composition
rules offer little to choose between candidates, accessibility may be the only discriminating
information available.

Doing this properly for a specific transcript is less about running a program than about the
choices around it, i.e. which transcript is the right one to fold, whether its annotated ends
are real, how much sequence context a region needs before its accessibility means anything,
and how to read a number against the spread among comparable sites. Those are the questions I
work on, and
:link-flat:`an accessibility assessment for a candidate list <https://rnaforecast.com/target-site-accessibility/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=gapmer-accessibility>`
is where that work gets done for a particular transcript.

Further reading
---------------

- Hill B, Jaques MR, Nair RR, Whiffin N, Wood MJA, Sanders SJ, Oliver PL, Hill AC, Rinaldi C.
  Accurately modeling RNase H-mediated antisense oligonucleotide efficacy.
  *Mol Ther Nucleic Acids* 37:103004 (2026). doi:10.1016/j.omtn.2026.103004. The source of
  ASO Atlas, and the first report that gapmers targeting unpaired regions outperform those
  targeting paired ones, by 8.5 per cent in their analysis.
- Mückstein U, Tafer H, Hackermüller J, Bernhart SH, Stadler PF, Hofacker IL. Thermodynamics
  of RNA–RNA binding. *Bioinformatics* 22:1177–82 (2006). doi:10.1093/bioinformatics/btl024.
  How an opening cost is combined with the energy of hybridisation.
- Tafer H, Ameres SL, Obernosterer G, Gebeshuber CA, Schroeder R, Martinez J, Hofacker IL.
  The impact of target site accessibility on the design of effective siRNAs.
  *Nat Biotechnol* 26:578–83 (2008). doi:10.1038/nbt1404.
- Lange SJ, Maticzka D, Möhl M, Gagnon JN, Brown CM, Backofen R. Global or local? Predicting
  secondary structure and accessibility in mRNAs. *Nucleic Acids Res.* 40:5215–26 (2012).
  doi:10.1093/nar/gks181. Why the sequence context around a region decides what its
  accessibility means.
- :link-flat:`RNAplfold tutorial: accessibility and opening energy on long RNAs <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`,
  the method applied to a single transcript, with the output explained.
