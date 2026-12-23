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
:summary: A three way junction in the 5′ untranslated region of interleukin-2 mRNA was predicted from sequence, then found by SHAPE probing in cells at the same coordinates. It folds on its own, binds ZRANB2, and an antisense oligonucleotide against it lowers IL-2 protein by 30 to 40 per cent.
:title: A druggable RNA structure in the IL-2 5′ UTR
:description: A three way junction predicted in the IL-2 5′ UTR, confirmed by SHAPE probing in cells, bound by ZRANB2, and targetable with an antisense oligonucleotide.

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
have clinical uses. What has not been available is a way to modulate it that does not go
through the protein or through degrading the whole transcript. This paper asks whether the
messenger RNA itself carries a structure specific enough to be targeted, and answers it by
predicting one, then going and looking for it.

The prediction came first
=========================

The region was selected computationally, before any probing. RNAFragFinder was used to find
base pairs that are reported consistently across prediction algorithms and stay stable across
overlapping sliding windows. The candidates were then filtered on stability and consensus. Out of everything detected in the IL-2 transcript, one fragment scored above 0.5,
i.e. it was predicted to fold the same way regardless of the sequence around it and showed
little tendency to adopt alternative conformations. Its score was 0.75. The selection also
required a size under 150 nucleotides and the architectural features that make a pocket, such
as multi-helix junctions and internal loops.

RNAfold put most nucleotides in that region at low Shannon entropy, i.e. each one is reliably
either paired or unpaired rather than sitting between the two. RNALfold gave it a Z-score of
−2.19, so the region is more stable than random sequence of the same length and composition,
which is the pattern one expects from a structure that has been maintained rather than one
that happens to form.

Two checks on how unusual it is
===============================

Alignment across vertebrates showed the element is conserved in humans and primates, with
compensatory mutations that preserve the structure, and absent from most other vertebrates,
whose IL-2 5′ UTRs are considerably shorter. That cuts both ways. It supports the structure
being real and maintained. It also means mice do not have it, which matters for anyone
planning preclinical work on this target in the standard autoimmune disease model.

The second check asked whether anything else in the transcriptome looks like it. SHAPEWarp
found no comparable reactivity signature in the HEK293 transcriptome, and covariance models
built with Infernal found no structurally similar motif in the human transcriptome. A binding
molecule that recognises this shape has little else to bind.

Then the experiment
===================

SHAPE mutational profiling was run on the full 1,029 nucleotide transcript, both on
synthetic RNA in vitro and in Jurkat cells four hours after activation, when IL-2 levels
peak. Candidate regions were picked by the combination of low reactivity and low Shannon
entropy, and one of them corresponded precisely to the computationally predicted region,
spanning nucleotides 103 to 195. That is the part worth pausing on, since the coordinates
were not adjusted after the fact.

The same fragment was then synthesised on its own, flanked by a SHAPE cassette, and probed in
isolation. Its reactivities correlated at 0.85 with the corresponding region in the full
transcript and the predicted structure was nearly identical, so the element folds
independently of its context and can be used as a stand-alone screening fragment. For a
screening campaign that is the difference between working with a 93 nucleotide construct and
working with a kilobase of mRNA.

A low resolution cryo-EM density map was used to build a three dimensional model by
comparative modelling. Twenty of the 28 base pairs from the probing data are present in it.
The resolution does not allow atomic interpretation. The model is one of several
conformations consistent with the density, which the paper says plainly.

What the structure does
=======================

Three results make it functional rather than merely present.

A 13-mer antisense oligonucleotide of DNA interspaced with locked nucleic acid analogues,
complementary to nucleotides 150 to 162 inside the junction, reduced IL-2 secretion by 30 to
40 per cent in activated Jurkat cells. A pool of four IL-2 siRNAs, used as a positive control
and acting on the whole transcript, reached 60 per cent. The structure therefore accounts for
part of the regulation and not all of it.

A pull-down with mass spectrometry identified zinc finger Ran-binding domain-containing
protein 2 as the strongest hit, together with U2AF1 and U2AF2, which are early spliceosome
factors. ZRANB2 recognises an AGGUAA(Nx)AGGUAA motif resembling a 5′ splice site, and that
motif sits exactly where the probing showed lower reactivity in cells than in vitro, i.e.
where something is protecting the RNA. Microscale thermophoresis gave a dissociation constant
of 937 nM, with no binding to an HIV-1 TAR control.

The junction also harbours a cryptic 5′ splice site, confirmed by RT-qPCR and sequencing in
Jurkat cells and in primary T cells.

Why this one is worth reading
=============================

The useful part is the order of operations. A region was chosen on thermodynamic and
comparative grounds alone, with criteria written down in advance, and it then survived
probing in cells at the predicted coordinates, folded the same way in isolation, and turned
out to be bound by a protein and to carry a splice site. The computational step was not a
rationalisation added after the biology, which is how structure predictions are often used.

The limits are equally worth stating. A 937 nM dissociation constant is modest, the
antisense effect is partial, the three dimensional model is low resolution, and the absence
of the element in mice complicates the obvious preclinical path. None of that changes the
main point, which is that a structure in an untranslated region can be found before the
experiment and can then be a target.

.. figure:: {static}/files/figures/nowacka-2027-il2-5utr-3wj.webp
   :alt: ZRANB2 bound to the three way junction in the IL-2 5′ UTR, and an antisense oligonucleotide displacing it
   :figclass: m-figure m-flat

   The three way junction in the IL-2 5′ UTR with ZRANB2 bound, and the effect of an antisense
   oligonucleotide directed against it. Nowacka et al., *iScience* 30(1):118564 (2027), CC BY 4.0.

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
