Choosing siRNA and ASO target sites from the folded transcript
##############################################################

:date: 2027-01-07
:status: draft
:tags: ViennaRNA; RNA structure prediction; tools; synthetic biology
:category: howto
:section: guides
:bridge: rna
:slug: sirna-aso-target-site-accessibility
:feedback: guide
:title: siRNA and ASO design: target site accessibility
:summary: Design tools rank siRNA and antisense oligonucleotide candidates from the properties of the oligo, i.e. GC content, thermodynamic asymmetry, seed rules. Whether the target site is open in the folded transcript is a separate question, and it is answered with RNAplfold and RNAup from the ViennaRNA Package. Worked example on the human TTR mRNA, the target of approved siRNA and antisense drugs, with all commands and every number from the run.
:description: How to rank siRNA and ASO target sites by accessibility in the folded transcript, with RNAplfold and RNAup. Worked example on human TTR mRNA, all commands included.

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   :link-flat:`ViennaRNA in practice <{filename}/rna-structure-prediction.rst>`, a series of tutorials. :link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>` · :link-flat:`SHAPE and chemical probing data <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>` · :link-flat:`RNAplfold and accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` · :link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>` · siRNA and ASO target sites (this post)

A design tool hands back a ranked list of siRNA or antisense candidates. Everything in that
ranking was computed from the oligonucleotide: GC content, the asymmetry of the two ends, runs
of identical nucleotides, seed complementarity against the transcriptome, sometimes a
machine learning score trained on past knockdown experiments. The target is present in that
calculation only as a string of letters to be matched.

Whether the site is reachable in the folded transcript is a different question. It takes a
different calculation to answer. A site that spends most of its time inside a helix has
to be opened before an oligonucleotide can bind it, and the energy for that comes out of the
energy gained from binding. This post computes that for a real therapeutic target and shows
how far the two questions disagree.

Every command below was run with ViennaRNA 2.8.0, and every number comes from that run.

The target
----------

Human transthyretin mRNA, RefSeq ``NM_000371.4``, 616 nucleotides, with the coding sequence
from 27 to 470. The 5' untranslated region is therefore 1 to 26 and the 3' untranslated region
471 to 616.

The transcript is a reasonable test case because decisions of exactly this kind have already
been taken on it in earnest. Patisiran and vutrisiran are approved siRNA drugs against TTR,
and inotersen is an approved antisense oligonucleotide against the same transcript. Patisiran
binds a conserved sequence in the 3' untranslated region.

.. code-block:: bash

   efetch -db nuccore -id NM_000371.4 -format fasta > ttr.fa

Folding the transcript
----------------------

:link-flat:`RNAplfold <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` slides a
window along the sequence and reports, for every position and every stretch up to a chosen
length, the probability that the stretch is completely unpaired. Two options decide the
answer, the maximum span of a base pair and the size of the averaging window. The values
below follow
`Lange et al. <https://doi.org/10.1093/nar/gks181>`_ (*Nucleic Acids Res.* 40:5215–26, 2012),
with the window set clearly larger than the span so that the error at the sequence ends stays
small.

.. code-block:: bash

   RNAplfold -W 240 -L 120 -u 21 < ttr.fa

``-u 21`` computes every stretch up to 21 nucleotides, which covers the 19-mer of an siRNA
guide and the 16 to 20-mer of a gapmer. The run takes a few seconds and writes ``TTR_lunp``,
one row per position and one column per length, where the entry in row ``i`` and column ``l``
is the probability that the stretch of ``l`` nucleotides ending at ``i`` is unpaired.

How much the sites differ
-------------------------

There are 598 possible 19-mer target sites in this transcript. Ranked by the probability
that all 19 nucleotides are unpaired at once:

.. code-block:: text

   most accessible    424-442  CDS    p = 0.1200   GC 52.6 %
                       34-52   CDS    p = 0.1150   GC 57.9 %
                      583-601  3' UTR p = 0.0911   GC 36.8 %

   least accessible   493-511  3' UTR p = 1.0e-09  GC 57.9 %
                      494-512  3' UTR p = 1.0e-09  GC 57.9 %

The best and the worst site differ by a factor of 1.2 × 10\ :sup:`8`. The distribution behind
that range is the part worth looking at:

.. code-block:: text

   p >= 0.1       2 sites   (0.3 %)
   p >= 0.01     32 sites   (5.4 %)
   p >= 0.001   146 sites   (24.4 %)
   median         3.7e-05

Half of all possible sites are closed with a probability of about 0.99997. Only 32 of 598
are open more than one per cent of the time. A design campaign that picks six candidates
without this calculation is drawing from a pool in which most entries are unreachable, and
the 3' untranslated region, where the approved siRNA binds, contains both the third most
accessible site in the transcript and the two least accessible ones.

What the sequence rules select instead
--------------------------------------

The conventional filters are a GC content between about 30 and 52 per cent, no long runs of
one nucleotide, a weak pair at the 5' end of the guide and a strong one at its 3' end, which
is what biases strand selection during loading. Applied to this transcript they keep 45 of
the 598 sites. Those 45 sit where accessibility is concerned:

.. code-block:: text

   median accessibility rank of the 45 filtered sites   221 of 598
   filtered sites in the less accessible half            15 of 45
   top-20 accessible sites that survive the filter        2 of 20

Across all 598 sites the correlation between GC content and the logarithm of accessibility
is −0.42, so GC content accounts for under a fifth of the variation. The two screens are
close to independent. Of the twenty sites with the lowest GC content, six reach the most
accessible fifth.

Neither screen replaces the other. A site that is open but has a GC content of 70 per cent is
a poor oligonucleotide, and a site that satisfies every sequence rule while sitting inside a
stable helix is a poor target. Running only the first screen is the usual case, because it is
the one most design tools implement. The combination was published from this group in
`Tafer et al. <https://doi.org/10.1038/nbt1404>`_ (*Nat Biotechnol* 26:578–83, 2008), which
measured the effect of target site accessibility on knockdown and built it into the design
tool RNAxs. The calculation below is that argument applied by hand, which is what a specific
transcript and a specific decision require.

Why the fragment has to be the whole transcript
-----------------------------------------------

Folding the coding sequence on its own is convenient, since that is often the part a project
has in a file. It changes the answer. The same 19-mers, computed once in the complete
transcript and once with the coding sequence as its own input:

.. code-block:: text

   rank in CDS alone   site       p alone   p in transcript   inflation
                   1   424-442     0.5392            0.1200       4.5 x
                   2    34-52      0.4873            0.1150       4.2 x
                   3    33-51      0.4230            0.0902       4.7 x
                   4    32-50      0.3448            0.0652       5.3 x
                   5    31-49      0.2195            0.0363       6.0 x
                   7    30-48      0.0872            0.0121       7.2 x

Every site looks three to seven times more open than it is, because the nucleotides that
would have paired with it were cut away. The ranking changes as well. Of the twenty most
accessible sites in the coding sequence folded alone, seven are among the twenty most
accessible in the complete transcript. For the 3' untranslated region folded alone the
overlap is five of twenty.

The rule that follows is the same one that holds for any local folding. Give the region its
real sequence context, and read no accessibility from the first or last window of whatever
was handed to the program. A transcript cut at its annotated ends has real ends, so there the
border effects are biology.

Accessibility is not the quantity the decision needs
----------------------------------------------------

Opening the site costs energy and forming the duplex releases it. The quantity that decides
whether an oligonucleotide binds is the sum of the two, which is what
:link-flat:`RNAup <https://viennarna.readthedocs.io/latest/usage/man/RNAup.html>` computes
after `Mückstein et al. <https://doi.org/10.1093/bioinformatics/btl024>`_
(*Bioinformatics* 22:1177–82, 2006). That paper also reports the relationship these
calculations rest on, namely that RNAi efficiency correlates with the binding energy between
siRNA and mRNA.

.. code-block:: bash

   # guide strand = reverse complement of the target site
   RNAup -b -o --interaction_first -w 25 < target_and_guide.fa

The twelve non-overlapping sites of this transcript with an accessibility above 0.001, sorted
by total binding energy, with the accessibility rank in the last column:

.. code-block:: text

        site     region   GC %   p(open)   dG total   duplex   opening   rank by p
     424-442     CDS      52.6    0.1200     -36.99   -37.60      0.54           1
     399-417     CDS      63.2    0.0044     -35.15   -40.70      3.83          10
      34-52      CDS      57.9    0.1150     -30.11   -38.00      7.71           2
     334-352     CDS      52.6    0.0037     -28.51   -37.12      8.24          11
     367-385     CDS      47.4    0.0066     -27.38   -34.00      5.06           9
     121-139     CDS      36.8    0.0021     -26.86   -30.41      3.40          12
     583-601     3' UTR   36.8    0.0911     -26.09   -30.31      4.18           3
     275-293     CDS      31.6    0.0073     -24.70   -29.41      4.49           8
       2-20      5' UTR   42.1    0.0179     -23.92   -32.40      7.54           6
     512-530     3' UTR   31.6    0.0098     -22.47   -27.00      3.20           7
     537-555     3' UTR   26.3    0.0225     -19.87   -24.51      4.08           4
     301-319     CDS      26.3    0.0193     -19.48   -26.01      4.81           5

Energies in kcal/mol. The two rankings agree at the top and disagree underneath it. Site
399–417 is tenth by accessibility and second by total energy, because a duplex of −40.7
kcal/mol pays the opening cost of 3.8 and leaves more than most open sites can offer. Site
537–555 is the reverse case, fourth by accessibility and eleventh by total energy, since
there is little to gain from a duplex at 26 per cent GC. The single least accessible site in
the whole transcript, 493–511 at p = 1.0 × 10\ :sup:`−9`, still reaches −27.2 kcal/mol in
total, which is better than half of this table.

Accessibility is the screen that removes the sites a sequence appears to offer and a structure
does not. The total binding energy is what the candidates are then ranked on.

Antisense oligonucleotides, where this differs
----------------------------------------------

A gapmer works through RNase H, which cleaves the RNA strand of a DNA:RNA heteroduplex, so
the same two questions apply. Three differences matter for the calculation.

- Length. Gapmers are typically 16 to 20 nucleotides. Accessibility falls steeply with
  length, which decides how many sites remain worth considering at all:

  .. code-block:: text

     length 16   best site p = 0.2212    67 sites with p >= 0.01
     length 18   best site p = 0.1391    42 sites with p >= 0.01
     length 20   best site p = 0.0900    25 sites with p >= 0.01

- The duplex is DNA:RNA, and the energy parameters in ViennaRNA are for RNA:RNA. The opening
  cost on the target side is computed correctly, since that is a property of the transcript
  alone. The hybridisation term is an approximation, so the total energies rank candidates
  rather than predict an affinity. Chemical modifications in the wings change it further, and
  no nearest neighbour parameter set in the package covers them.
- RNase H needs a contiguous stretch of the heteroduplex, so a site that is open only in
  parts is worth less than its average suggests. Reading the accessibility of the full gap
  length, not of the whole oligonucleotide, keeps that distinction.

What this does not settle
-------------------------

The calculation covers one of the reasons a candidate fails. It says nothing about delivery
to the tissue, about off-target seed matches elsewhere in the transcriptome, about immune
recognition of the backbone, or about the modifications that make an oligonucleotide a drug.

Three limits belong to the structure prediction itself. The transcript is folded at
equilibrium at 37 °C, while a real mRNA folds as it is transcribed and is held by proteins
that no energy model contains. Alternative transcript ends and splice forms give a different
molecule to fold, and the reference transcript is a choice, not a fact. Where a decision
rests on a single site, reactivities from a probing experiment can be folded in with
``--shape``, as in the
:link-flat:`SHAPE tutorial <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>`,
and reporting accessibility with and without the data shows how much of the answer the model
is supplying on its own.

The order of work
-----------------

1. Take the complete transcript, from the annotated start to the annotated end, not the
   coding sequence and not a window around a favourite region.
2. Run RNAplfold with a span and a window chosen deliberately, and report both numbers. An
   accessibility can only be reproduced by somebody who has them.
3. Rank every site of the intended length by the probability that it is unpaired.
4. Apply the sequence rules to that ranking rather than to the sequence, which keeps the two
   screens apart and shows what each one removed.
5. Compute the total binding energy for the survivors with RNAup and rank on it.
6. Carry two or three sites from different parts of the transcript into synthesis, since the
   model is a prediction and the ranking is the hypothesis being tested.

Each of these steps is cheap. The experiment that follows a wrong one is not, which is
:link-flat:`worked out in numbers elsewhere <{filename}/blog/2026-11-15-what-a-wrong-rna-structure-costs.rst>`.

Further reading
---------------

- :link-flat:`RNAplfold tutorial: accessibility and opening energy on long RNAs <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`,
  the parameters, the ``_lunp`` file and the border effect in full.
- :link-flat:`RNA secondary structure prediction <{filename}/rna-structure-prediction.rst>`,
  what a prediction computes and when to trust it.
- Mückstein U, Tafer H, Hackermüller J, Bernhart SH, Stadler PF, Hofacker IL. Thermodynamics
  of RNA–RNA binding. *Bioinformatics* 22:1177–82 (2006).
  doi:10.1093/bioinformatics/btl024.
- Lange SJ, Maticzka D, Möhl M, Gagnon JN, Brown CM, Backofen R. Global or local? Predicting
  secondary structure and accessibility in mRNAs. *Nucleic Acids Res.* 40:5215–26 (2012).
  doi:10.1093/nar/gks181.
- Tafer H, Ameres SL, Obernosterer G, Gebeshuber CA, Schroeder R, Martinez J, Hofacker IL.
  The impact of target site accessibility on the design of effective siRNAs.
  *Nat Biotechnol* 26:578–83 (2008). doi:10.1038/nbt1404.
