Choosing siRNA and ASO target sites from the folded transcript
##############################################################

:date: 2026-12-23
:tags: ViennaRNA; RNA structure prediction; antisense oligonucleotide; siRNA design
:category: howto
:section: guides
:bridge: rna
:slug: sirna-aso-target-site-accessibility
:feedback: guide
:title: siRNA and ASO design: target site accessibility
:summary: Sequence filters rank siRNA and antisense candidates without measuring whether their target sites are open in the folded transcript. On human TTR mRNA, only two of the twenty most accessible 19-mers pass the sequence filter used here. The example uses RNAplfold and RNAup to separate accessibility from predicted binding energy.
:description: Rank siRNA and antisense target sites with RNAplfold and RNAup. A worked human TTR mRNA example shows where sequence and accessibility disagree.
:social_image: {static}/static/og-sirna-aso-target-site-accessibility-1200x630.png

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   :link-flat:`ViennaRNA in practice <{filename}/rna-structure-prediction.rst>`, a series of tutorials. :link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>` · :link-flat:`SHAPE and chemical probing data <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>` · :link-flat:`RNAplfold and accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` · :link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>` · siRNA and ASO target sites (this post) · :link-flat:`RNAfold web server <{filename}/blog/2026-12-29-rnafold-web-server.rst>`

A ranked list from an siRNA design tool may tell you a good deal about the guide and very little about the folded target. GC content and terminal asymmetry are properties of the duplex sequence. Seed matches help assess potential off-target interactions. None of these measures the probability that the intended site is unpaired in the transcript.

On the 616 nucleotide human TTR reference mRNA, only 32 of 598 possible 19-mers have a predicted probability of being fully open of at least 0.01. Of the twenty most accessible sites, two pass the sequence filter used below. RNAplfold estimates the probability of opening a site and RNAup adds the predicted energy of forming the RNA duplex. The two rankings differ even within this small transcript.


The TTR mRNA used for the calculation
-------------------------------------

Human transthyretin mRNA, RefSeq NM_000371.4, has 616 nucleotides. The CDS runs
from 27 to 470, leaving nt 1–26 and 471–616 in the annotated untranslated
regions. Patisiran and vutrisiran are approved siRNA drugs against TTR, and
eplontersen is an approved antisense oligonucleotide against the same
transcript. Inotersen, the first approved gapmer against TTR, lost its US
approval in February 2025 and is being discontinued in the EU from March 2027.
Patisiran binds a genetically conserved sequence in the 3′ UTR, and the two
gapmers share one 20-mer sequence in the same region. The calculation below
uses the reference sequence, not the chemically modified drug strands.


RNAplfold estimates the probability that a whole target site is open
--------------------------------------------------------------------

:link-flat:`RNAplfold <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`
averages local partition function calculations over windows along the sequence.
The probability for a 19-mer is the probability that all nineteen positions are
unpaired together. Multiplying nineteen single nucleotide probabilities would
discard their dependence on the same fold.

The numbers below were calculated using RNAplfold with a window of 240 nt and a maximum base pair
span of 120 nt, reporting unpaired stretches up to 21 nt. The span lies inside
the range of 100 to 150 nt within which `Lange et al. <https://doi.org/10.1093/nar/gks181>`__ (2012)
found local folding performance to differ little, and the window is set well
above the span, since a window equal to the span inflates the probabilities
of long range pairs. Their own evaluations use a window of the span plus
50 nt. A different span admits different pairs, so the settings belong with
any reported probability. How the calculation is run, and how the probability
file is read, is the subject of the
:link-flat:`RNAplfold tutorial <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`.

How far the 19-mer accessibility ranks spread
---------------------------------------------

There are 598 possible sites. The three highest probabilities and the two
lowest in this calculation are shown below.

.. code-block:: text

   most accessible    424-442  CDS    p = 0.1200   GC 52.6 %
                        34-52  CDS    p = 0.1150   GC 57.9 %
                      583-601  3' UTR p = 0.0911   GC 36.8 %

   least accessible   494-512  3' UTR p = 1.0e-09  GC 57.9 %
                      493-511  3' UTR p = 1.0e-09  GC 57.9 %

The ratio of the highest to the lowest probability is about 1.2 × 10\ :sup:`8`.
The two smallest values round to the same number in the table. The distribution
is more useful for choosing a shortlist.

.. code-block:: text

   p >= 0.1       2 sites  (0.3 %)
   p >= 0.01     32 sites  (5.4 %)
   p >= 0.001   146 sites  (24.4 %)
   median         3.7e-05

Half the sites have a predicted probability of being closed of approximately
0.99996 or higher. The 3′ UTR contains the third most accessible site and the
two least accessible sites. The location of the approved siRNA in that UTR does
not make the entire UTR accessible.

The approved siRNA's own site makes the point. Its sequence occurs once in the
transcript, at nucleotides 518 to 536, where this calculation gives a
probability of 0.00010 and rank 268 of 598. The gapmer site of inotersen and
eplontersen, at nucleotides 508 to 527 of the same record, reaches 0.0014
and rank 95 of the 597 possible 20-mers. Accessibility ranks candidate sites.
It does not predict efficacy, since the patisiran site sits in the middle of
this ranking while the gapmer site falls within the most accessible sixth.

The ranking depends on the two locality settings. The same sites recomputed
with a span of 150 nt and a window of 300 nt, which is what the RNAplfold
tutorial uses, and with the span of 100 nt that Lange et al. report for
accessibility, give a different order.

.. code-block:: text

   window  span   three most accessible     rank of 583-601
      240   120   424-442, 34-52, 583-601                 3
      300   150   424-442, 1-19, 2-20                    20
      150   100   424-442, 35-53, 34-52                 112

Only 424–442 is first in all three calculations. The third ranked site under
the settings used here lies 15 nt from the annotated 3′ end. Lange et al.
exempt the real ends of an input sequence from the border correction in
LocalFold, so the upward bias they measure at artificial window borders,
which reaches about 10 nt, does not apply to it. The missing poly(A) tail does
change its estimate, as shown below. A site near either end deserves both
checks before it reaches a shortlist.

The same ranking, run over a design list and reported for every site in it, is offered as a
commissioned assessment at `rnaforecast.com/target-site-accessibility <https://rnaforecast.com/target-site-accessibility/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=aso-accessibility&utm_content=sirna-aso-target-sites-early>`__.


How siRNA sequence filters change the shortlist
-----------------------------------------------

For this comparison the filter keeps sites with 30–52 percent GC, no run of
four identical bases, an A or U at the guide 5′ end and a G or C at its 3′
end. The terminal bases are a simple proxy for asymmetry, not a calculation
of terminal duplex stability. Seed matches and transcriptome specificity
remain to be checked separately.

The filter keeps 45 of 598 sites. Here is where they fall when all sites are
ranked by accessibility, with rank 1 assigned to the highest probability.

.. code-block:: text

   median accessibility rank of the 45 filtered sites   221 of 598
   filtered sites in the less accessible half             15 of 45
   top-20 accessible sites that survive the filter        2 of 20

Across the 598 sites the correlation between GC content and log10 accessibility
is −0.42. Six of the twenty sites with the lowest GC content rank among the
119 most accessible, i.e. the most accessible fifth. GC content alone explains
under a fifth of the variation in log accessibility in this example. The filter
and the accessibility calculation answer different questions.

The combination was developed in `Tafer et al. <https://doi.org/10.1038/nbt1404>`__ (2008),
which examined target site accessibility and siRNA efficacy and incorporated
accessibility into RNAxs. The filter here is a transparent illustration of
sequence selection. It does not reproduce the complete RNAxs scoring model.
Sfold, described in `Ding et al. <https://doi.org/10.1093/nar/gkh449>`__ (2004),
combines target accessibility with duplex thermodynamics and empirical rules in
its siRNA module, and carries a separate module for antisense oligonucleotides,
so accessibility is not absent from the published tools. The point here concerns
sequence-first filters and any tool that reports no accessibility estimate for the site.

Why folding the CDS alone changes ASO target accessibility
----------------------------------------------------------

Folding only the CDS (nucleotides 27–470) on its own removes potential pairing
partners in the UTRs. The same 19-mers then receive different probabilities.

.. code-block:: text

   rank in CDS alone   site       p alone   p in transcript   inflation
                   1   424-442     0.5392            0.1200       4.5 x
                   2    34-52      0.4873            0.1150       4.2 x
                   3    33-51      0.4230            0.0902       4.7 x
                   4    32-50      0.3448            0.0652       5.3 x
                   5    31-49      0.2195            0.0363       6.0 x
                   7    30-48      0.0872            0.0121       7.2 x

The six sites shown appear about four to seven times more open in the isolated
CDS. Only seven of its twenty highest ranked sites are in the top twenty of
the full transcript. For the isolated 3′ UTR the overlap is five of twenty.
These comparisons use transcript coordinates after mapping the shorter sequences
back to the reference.

Use the complete annotated transcript where possible. If only a fragment is
available, report its boundaries and avoid interpreting the first and last
windows as though the missing sequence were present. An annotated transcript
end is a biological boundary for that isoform. An arbitrary cut in a CDS is not.

The reference transcript also carries no poly(A) tail, so its 3′ end is not the
end an oligonucleotide meets in a cell. Appending 150 adenosines lowers the
probability for 583–601 from 0.0911 to 0.0334 and moves 537–555 from rank 12
to rank 36 among the same 598 sites, while 34–52 in the CDS is unchanged at
0.1150. The direction is not uniform, since the site at 518–536 rises from
0.00010 to 0.0054.

RNAup adds the cost of binding an oligonucleotide
-------------------------------------------------

Opening a site costs free energy. Duplex formation can compensate for that cost.
RNAup estimates the interaction using the approach of `Mückstein et al. <https://doi.org/10.1093/bioinformatics/btl024>`__ (2006).
With `-b` it includes the opening contributions of both RNAs. The default RNA
parameters describe RNA:RNA interactions, so the gapmer caveat below matters
when interpreting the totals.

The panel below is twelve 19-mer sites with their reverse complements as guides,
run through RNAup with `-b -o --interaction_first -w 25`, where `-w` caps the
length of the interaction region. The sites are a comparison panel, including
candidates that fail the sequence filter, rather than an exhaustive set of
sites above the accessibility threshold. RNAup can report a shorter optimal
interaction within a proposed site, so the coordinates name the designed
19-mers while the energies are those of the predicted interactions.
Energies are in kcal/mol.

.. code-block:: text

        site     region   GC %   p(open)   dG total   duplex   opening   rank by p
     424-442     CDS      52.6    0.1200    -36.99   -37.60      0.54          1
     399-417     CDS      63.2    0.0044    -35.15   -40.70      3.83         60
      34-52      CDS      57.9    0.1150    -30.11   -38.00      7.71          2
     334-352     CDS      52.6    0.0037    -28.51   -37.12      8.24         69
     367-385     CDS      47.4    0.0066    -27.38   -34.00      5.06         42
     121-139     CDS      36.8    0.0021    -26.86   -30.41      3.40         94
     583-601     3' UTR   36.8    0.0911    -26.09   -30.31      4.18          3
     275-293     CDS      31.6    0.0073    -24.70   -29.41      4.49         39
       2-20      5' UTR   42.1    0.0179    -23.92   -32.40      7.54         15
     512-530     3' UTR   31.6    0.0098    -22.47   -27.00      3.20         33
     537-555     3' UTR   26.3    0.0225    -19.87   -24.51      4.08         12
     301-319     CDS      26.3    0.0193    -19.48   -26.01      4.81         14

The opening column is the target contribution. The total also includes the
guide opening contribution printed by RNAup, with rounding in the displayed
values. For 424–442 it is 0.07 kcal/mol, and for 399–417 it is about 1.73.
The latter site ranks sixtieth by full-site accessibility and second by total
energy in this panel. Its 63.2 per cent GC would exclude it under the sequence
filter above.

For 537–555 the full-transcript accessibility rank is 12. It is fourth by
accessibility and eleventh by total energy in the panel. Its low GC limits the
predicted duplex gain. Even 493–511, which ranks 597th of 598 by accessibility,
gives an RNAup total of −27.16 kcal/mol with the specified guide. A favourable
total alone does not establish that the site can be reached on the timescale
of an experiment.

The two approved target sites are absent from the panel. A scan of all 598
sites with the same options puts the patisiran site at −22.73 kcal/mol and rank
463 by total, and gives the gapmer site −24.07 kcal/mol. The site at 493–511
reaches rank 181 by that total while ranking 597th by accessibility,
which is the divergence this section is about.

Gapmer ASO design changes the length and the duplex model
---------------------------------------------------------

A gapmer recruits RNase H to a DNA:RNA heteroduplex. Gapmers commonly span
16–20 nt. With the same local folding settings, the best site becomes less
likely to be fully open as the requested stretch grows.

.. code-block:: text

   length 16   best site p = 0.2212    67 sites with p >= 0.01
   length 18   best site p = 0.1391    42 sites with p >= 0.01
   length 20   best site p = 0.0900    25 sites with p >= 0.01

For a gapmer, the contiguous DNA gap matters to RNase H recruitment. A
whole-oligo opening probability is a stringent screen. One can also examine the
gap length at its actual position within the proposed heteroduplex.
Accessibility of the gap alone leaves the cost of opening the wings unresolved.

Scoring the gap instead of the whole oligonucleotide changes the shortlist.
For 20-mers with a central gap of 10 nt, the probability that the gap alone
is open has a median of 0.0047 against 2.3e-05 for the whole oligonucleotide,
and the twenty best sites by the two criteria share one member. The site of
inotersen and eplontersen is consistent on both, at rank 95 by the whole
20-mer and rank 93 by its central 10 nt. Which criterion to rank on depends
on whether the wings are expected to invade the surrounding structure or to
find it already open, since the whole-oligo probability includes the cost of
opening the wings and the gap-only probability does not.

The target opening term is a property of the RNA model. The RNA:RNA
hybridisation term in this run approximates a DNA:RNA duplex poorly, and
modified wings introduce further differences. The standard parameter set
used here does not describe the chemistry of a particular LNA or other
modified gapmer. Use the totals as a model-dependent comparison and avoid
treating them as measured affinities.

What the accessibility calculation leaves open
----------------------------------------------

The model uses equilibrium thermodynamics at 37 °C. Cellular transcripts fold
during transcription and interact with proteins absent from this calculation.
Alternative ends and splice forms change the input sequence. Local folding
also excludes pairs beyond the chosen span.

Where a decision rests on one site, examine sensitivity to the window and span
and, where available, use probing data as constraints. The
:link-flat:`SHAPE tutorial <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>`
describes the use of reactivities in folding. Compare constrained and
unconstrained estimates at the site. An antisense oligonucleotide directed at
a structured site that was probed with SHAPE-MaP is described in
:link-flat:`IL-2 mRNA structure and antisense targeting of the 5′ UTR <{filename}/blog/2026-12-23-druggable-structure-il2-5utr.rst>`.
Delivery, backbone chemistry and off-target activity still require
separate assessment.

The order of work for a target-site shortlist
---------------------------------------------

Take the complete transcript and record its accession and version. Compute the
unpaired probabilities for the intended guide length with the chosen span and
window. Apply the sequence and specificity filters to the resulting candidates,
keeping the reason for each exclusion.

For survivors, inspect the RNAup interaction coordinates and energy components.
Carry two or three sites from different regions into synthesis where the
project allows it. The ranking is a hypothesis about which sites to test.
Record the transcript and folding settings alongside the experimental results.

The same analysis is also done as commissioned work, and what it covers for
gapmer, ASO and siRNA design is set out in the
`target site accessibility assessment <https://rnaforecast.com/target-site-accessibility/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=aso-accessibility&utm_content=sirna-aso-target-sites>`__ at RNA Forecast.
