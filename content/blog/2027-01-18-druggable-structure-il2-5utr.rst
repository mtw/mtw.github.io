Finding a druggable structure in the 5′ UTR of IL-2 mRNA
########################################################

:date: 2027-01-18
:status: draft
:tags: RNA structure prediction; RNA-protein interaction; ViennaRNA
:category: publications
:doi: 10.1016/j.isci.2026.118564
:paper_title: Identification of a region within the 5′ UTR of interleukin-2 mRNA offers a promising strategy for drug development for autoimmune disorders
:journal: iScience
:year: 2027
:paper_license: CC BY 4.0
:paper_authors: Martyna Nowacka, Julita Nowicka, Joanna Grochowska, Magdalena Kulma, Agnieszka Belczyk-Ciesielska, Katarzyna M. Gluchowska, Krzysztofa Odrzywol, Agnieszka Zagozdzon, Tomasz K. Wirecki, Chandran Nithin, Bartlomiej Surpeta, Xiaobing Zhang, Jiannan Zhao, Wojciech Czestkowski, Sylwia Olejniczak, Lukasz Joachimiak, Bartlomiej Hofman, Joanna Sztuba-Solinska, Katarzyna Drzewicka, Angelika Muchowicz, Michael T. Wolfinger, Roman Blaszczyk, Irina Tuszynska, Janusz M. Bujnicki, Zbigniew Zaslona
:slug: druggable-structure-il2-5utr
:summary: A three way junction in the 5′ untranslated region of interleukin-2 mRNA, identified computationally and then probed by SHAPE in vitro and in activated T cells. It binds ZRANB2, carries a cryptic splice site, and an antisense oligonucleotide against it lowers IL-2 secretion by 30 to 40 per cent.
:title: A druggable RNA structure in the IL-2 5′ UTR
:description: A three way junction in the IL-2 5′ UTR supported by SHAPE probing, bound by a ZRANB2 fragment, and responsive to an antisense oligonucleotide in activated T cells.

.. role:: link-flat-strong(link)
  :class: m-flat m-text m-strong

.. role:: link-flat(link)
  :class: m-flat m-text

.. role:: ul
  :class: m-text m-ul

.. role:: doi(link)
  :class: doi

Interleukin-2 is a well studied target. It has been worked on for fifty years, it sits at the
centre of how regulatory and effector T cells are balanced, and both raising and lowering it
have clinical uses. This paper asks whether the messenger RNA itself carries a structure
distinct enough to be targeted, and goes at it by picking a candidate computationally and
then probing it.

The computational prediction
============================

The region was picked out computationally. RNAFragFinder was used to find
base pairs that are reported consistently across prediction algorithms and stay stable across
overlapping sliding windows. The candidates were then filtered on stability and consensus. Out of everything detected in the IL-2 transcript, one fragment scored above 0.5,
i.e. it was predicted to fold the same way regardless of the sequence around it and showed
little tendency to adopt alternative conformations. Its score was 0.75. The selection also
took account of a length not exceeding 150 nucleotides and the architectural features that
might accommodate a ligand, such as multi-helix junctions and internal loops.

RNAfold put most nucleotides in that region at low Shannon entropy, i.e. their pairing state
is well defined across the predicted ensemble rather than ambiguous. RNALfold gave it a
Z-score of −2.19, so the region has a lower predicted free energy than random sequence of the
same length and composition. The authors read that as consistent with a structure that has
been maintained, which is an interpretation rather than a measurement of selection.

Two checks on how unusual it is
===============================

Alignment across vertebrates put the element in humans and primates, with compensatory
mutations that preserve the structure, and not in most other vertebrates, whose IL-2 5′ UTRs
are considerably shorter. Only 20 of the 158 aligned sequences were curated RefSeq
transcripts, and of those only the human one carried the region, so the comparison leans on
computational gene models. That cuts both ways. It supports the structure
being real and maintained. It also means mice do not have it, which matters for anyone
planning preclinical work on this target in the standard autoimmune disease model.

The second check asked whether anything else in the transcriptome looks like it. SHAPEWarp
found no comparable reactivity signature in the HEK293 transcriptome, and covariance models
built with Infernal found no structurally similar motif in the human transcriptome. Neither
search says how selectively a molecule would bind the region in a cell, since a ligand could
recognise a smaller motif or a conformation these searches do not represent.

Then the experiment
===================

SHAPE mutational profiling was run on the 1,029 nucleotide transcript in vitro, and in
Jurkat cells on nucleotides 1 to 714, which is as far as the transcript could be amplified.
Cells were probed four hours after activation, within the window in which IL-2 mRNA peaks.
Candidate regions were picked by the combination of low reactivity and low Shannon entropy,
and one of them corresponded to the computationally predicted region, spanning nucleotides
103 to 195. The secondary structure drawn for the full transcript was itself modelled using
the in vitro SHAPE data as constraints, so this is an agreement between the prediction and
the probing rather than an independent test of every predicted base pair.

An extended construct spanning nucleotides 62 to 223, flanked by a SHAPE cassette, was then
probed on its own. Its reactivities correlated at 0.85 with the corresponding region in the
full transcript and the SHAPE-guided structures were nearly identical, which suggests the
element folds much the same way outside its context under the conditions tested. The 93
nucleotide junction itself was what went into the pull-down and the cryo-EM work.

A cryo-EM density map at 8.87 Å was used to build a three dimensional model by comparative
modelling. The model keeps 20 of the 28 base pairs of the SHAPE-derived secondary structure,
which measures how far the model agrees with that structure rather than resolving the pairs
directly. The resolution does not allow atomic interpretation. The model is one of several
conformations consistent with the density, which the paper says plainly.

What the structure does
=======================

Three results make it functional rather than merely present.

A 13-mer antisense oligonucleotide of DNA interspaced with locked nucleic acid analogues,
complementary to nucleotides 150 to 162 inside the junction, reduced IL-2 secretion by 30 to
40 per cent in activated Jurkat cells. A pool of four IL-2 siRNAs, used as a positive control
and designed to lower IL-2 mRNA overall, reached 60 per cent. The experiment does not isolate
which interaction or structural change produced the drop. The groups are also small, at two
replicates for the mock and siRNA conditions and four for the oligonucleotide. It is worth
noting that the authors treat the partial effect as the point rather than as a shortfall,
since complete suppression of IL-2 would damage adaptive immunity, and they argue a 30 to 40
per cent reduction is what an autoimmune indication actually wants.

A pull-down with mass spectrometry identified zinc finger Ran-binding domain-containing
protein 2 as the strongest hit, together with U2AF1 and U2AF2, which recognise the 3′ splice
site and recruit U2 snRNP at the start of spliceosome assembly. ZRANB2 recognises an AGGUAA(Nx)AGGUAA motif resembling a 5′
splice site, and that motif overlaps the positions where probing showed lower reactivity in
cells than in vitro, which is consistent with a protein sitting there without identifying
ZRANB2 as the cause. Microscale thermophoresis gave a dissociation constant of 937 nM for the
ZRANB2 F1F2 fragment rather than the full-length protein, with no specific interaction
detected for an HIV-1 TAR control, again on two replicates.

The junction also harbours a cryptic 5′ splice site, found by RT-qPCR and Sanger sequencing
in Jurkat cells and in primary T cells. The predominant product of that splicing removes the
junction itself along with the start codon and the signal peptide coding sequence, so the
event does more than trim the untranslated region.

The small molecules did not follow
==================================

This is the part a reader planning similar work should not skip. The 3WJ was put through a
DNA-encoded library screen, twenty compounds were resynthesised off-DNA, and one of them,
OAT-6553, lowered IL-2 mRNA and protein in primary human T cells and in Jurkat cells. Binding
of that compound to the 3WJ could not be reliably demonstrated by surface plasmon resonance,
microscale thermophoresis or isothermal titration calorimetry. The cellular activity is
therefore not tied to the RNA target. The paper says so in its limitations rather than
burying it. The authors make a fair point in passing, which is that reporting the negative
result is itself useful, because biophysical assays for small molecule binding to structured
RNA are not yet a settled methodology.

Why this one is worth reading
=============================

The useful part is how far a computational selection got. A region picked on thermodynamic
and comparative grounds landed on a stretch of low SHAPE reactivity and low Shannon entropy,
kept a similar reactivity profile when probed outside its context, and turned out to bind a
protein and to carry a splice site. That is a good deal more than a prediction usually
survives. The paper does not document whether the pairing pattern was fixed before the
probing, so the agreement is worth reporting as agreement and not as a prospective test.

The limits deserve the same plainness. Direct binding of the small molecules could not be
confirmed, the antisense effect is partial and its mechanism is not pinned to the junction,
the probing in cells covered only the first two thirds of the transcript, the three
dimensional model sits at 8.87 Å, and mice do not carry the element at all, which complicates
the obvious preclinical path. What the work establishes is a structured, conserved and
functional region, and a case for treating it as a target, rather than a validated one.

.. figure:: {static}/files/figures/nowacka-2027-il2-5utr-3wj.webp
   :alt: Model of ZRANB2 bound to the three way junction in the IL-2 5′ UTR, with an antisense oligonucleotide directed against the same region
   :figclass: m-figure m-flat

   The proposed model, in which ZRANB2 binds the three way junction in the IL-2 5′ UTR and an
   antisense oligonucleotide directed against the region lowers IL-2 synthesis. The two were
   measured in separate experiments and the causal link between them is not established.
   Nowacka et al., *iScience* 30(1):118564 (2027), CC BY 4.0.

How the accessibility question is set up before an oligonucleotide is designed, and why a
predicted structure has to be checked rather than trusted, is the subject of
:link-flat:`RNAplfold and target site accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`.

.. frame:: Abstract

   Targeting mRNA offers novel therapeutic opportunities by indirect modulation of pathological proteins. RNAs adopt defined three-dimensional structures, which are essential for regulating the mRNA biological functions. Through integrated computational analyses, chemical probing, and pull-down approaches, we identified a three-way junction (3WJ) within the 5′ untranslated region of interleukin-2 (IL-2) mRNA—a clinically validated target in oncology and inflammation. We confirmed that the 3WJ structure plays a regulatory role in IL-2 translation, harbors a cryptic splice site, and contains motifs specifically recognized by zinc finger Ran-binding domain-containing protein 2. These findings identify a previously uncharacterized, functional, and structurally stable region within the IL-2 mRNA and establish a foundation for rational design and development of small-molecule modulators of IL-2 protein expression, providing a novel therapeutic route for IL-2 dysregulation-related diseases.

Citation
========

  | :link-flat-strong:`Identification of a region within the 5′ UTR of interleukin-2 mRNA offers a promising strategy for drug development for autoimmune disorders <https://doi.org/10.1016/j.isci.2026.118564>`
  | Martyna Nowacka, Julita Nowicka, Joanna Grochowska, Magdalena Kulma, Agnieszka Belczyk-Ciesielska, Katarzyna M. Gluchowska, Krzysztofa Odrzywol, Agnieszka Zagozdzon, Tomasz K. Wirecki, Chandran Nithin, Bartlomiej Surpeta, Xiaobing Zhang, Jiannan Zhao, Wojciech Czestkowski, Sylwia Olejniczak, Lukasz Joachimiak, Bartlomiej Hofman, Joanna Sztuba-Solinska, Katarzyna Drzewicka, Angelika Muchowicz, :ul:`Michael T. Wolfinger`, Roman Blaszczyk, Irina Tuszynska, Janusz M. Bujnicki, Zbigniew Zaslona
  | *iScience* 30(1):118564 (2027) | :doi:`doi:10.1016/j.isci.2026.118564 <https://doi.org/10.1016/j.isci.2026.118564>` | :link-flat:`PDF <{static}/files/papers/Nowacka-2027.pdf>`

See also
========

  | :link-flat-strong:`Identification of conserved RNA regulatory switches in living cells using RNA secondary structure ensemble mapping and covariation analysis <{filename}/blog/2025-06-17-Conserved-RNA-Regulatory-Switches-in-Living-Cells.rst>`
  | Ivana Borovská, Chundan Zhang, Sarah-Luisa J. Dülk, Edoardo Morandi, Marta F. S. Cardoso, Billal M. Bourkia, Daphne A. L. van den Homberg, :ul:`Michael T. Wolfinger`, Willem A. Velema, Danny Incarnato
  | *Nat. Biotechnol.* 44(6):989–1001 (2026) | :doi:`doi:10.1038/s41587-025-02739-0 <https://doi.org/10.1038/s41587-025-02739-0>`
