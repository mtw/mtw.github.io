Choosing siRNA and ASO target sites from the folded transcript
##############################################################

:date: 2027-01-07
:status: draft
:tags: ViennaRNA; RNA structure prediction; antisense oligonucleotide design; siRNA design; RNAplfold
:category: howto
:section: guides
:bridge: rna
:slug: sirna-aso-target-site-accessibility
:feedback: guide
:title: siRNA and ASO design: target site accessibility
:summary: Sequence filters rank siRNA and antisense candidates without measuring whether their target sites are open in the folded transcript. On human TTR mRNA, only two of the twenty most accessible 19-mers pass the sequence filter used here. The example uses RNAplfold and RNAup to separate accessibility from predicted binding energy.
:description: Rank siRNA and antisense target sites with RNAplfold and RNAup. A worked human TTR mRNA example shows where sequence and accessibility disagree.

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   :link-flat:`ViennaRNA in practice <{filename}/rna-structure-prediction.rst>`, a series of tutorials. :link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>` · :link-flat:`SHAPE and chemical probing data <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>` · :link-flat:`RNAplfold and accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` · :link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>` · siRNA and ASO target sites (this post)

A ranked list from an siRNA design tool may tell you a good deal about the guide and very little about the folded target. GC content and terminal asymmetry are properties of the duplex sequence. Seed matches help assess potential off-target interactions. None of these measures the probability that the intended site is unpaired in the transcript.

On the 616 nucleotide human TTR reference mRNA, only 32 of 598 possible 19-mers have a predicted probability of being fully open of at least 0.01. Of the twenty most accessible sites, two pass the sequence filter used below. RNAplfold estimates the probability of opening a site and RNAup adds the predicted energy of forming the RNA duplex. The two rankings differ even within this small transcript.

The commands use ViennaRNA 2.8.0. The Python examples require its `RNA` bindings. Coordinates are one-based and inclusive throughout.

The TTR mRNA used for the calculation
-------------------------------------

Human transthyretin mRNA, RefSeq NM_000371.4, has 616 nucleotides. The CDS runs from 27 to 470, leaving nt 1–26 and 471–616 in the annotated untranslated regions. Patisiran and vutrisiran are approved siRNA drugs against TTR, and inotersen is an approved antisense oligonucleotide against the same transcript. Patisiran targets a sequence in the 3′ UTR. The calculation below uses the reference sequence, not the chemically modified drug strands.

.. code-block:: bash

   efetch -db nuccore -id NM_000371.4 -format fasta > ttr.fa
   sed '1c\>TTR' ttr.fa > ttr_named.fa
   mv ttr_named.fa ttr.fa
   RNAplfold --version
   RNAup --version

The header is shortened so that the probability file is called `TTR_lunp`. If Entrez Direct is unavailable, the same versioned FASTA can be downloaded from `NCBI <https://www.ncbi.nlm.nih.gov/nuccore/NM_000371.4?report=fasta>` and saved as `ttr.fa`.

RNAplfold estimates the probability that a whole target site is open
--------------------------------------------------------------------

:link-flat:`RNAplfold <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` averages local partition function calculations over windows along the sequence. The probability for a 19-mer is the probability that all nineteen positions are unpaired together. Multiplying nineteen single nucleotide probabilities would discard their dependence on the same fold.

.. code-block:: bash

   RNAplfold -W 240 -L 120 -u 21 < ttr.fa

The window is 240 nt and the maximum base pair span is 120 nt. These settings follow the local folding approach of `Lange et al. <https://doi.org/10.1093/nar/gks181>` (2012). They define the model used here and should accompany any reported probability. A different span can admit different pairs. The window is deliberately larger than the span to reduce boundary effects.

The `-u 21` option reports unpaired stretches up to 21 nt in `TTR_lunp`. Row `i` and column length `l` give the probability that nt `i-l+1` through `i` are unpaired. For a site starting at `s`, read row `s+18` for a 19-mer. The first rows lack values for stretches that would extend before the transcript.

How far the 19-mer accessibility ranks spread
---------------------------------------------

There are 598 possible sites. The three highest probabilities and the two lowest in this calculation are shown below.

.. code-block:: text

   most accessible    424-442  CDS    p = 0.1200   GC 52.6 %
                        34-52  CDS    p = 0.1150   GC 57.9 %
                      583-601  3' UTR p = 0.0911   GC 36.8 %

   least accessible   493-511  3' UTR p = 1.0e-09  GC 57.9 %
                      494-512  3' UTR p = 1.0e-09  GC 57.9 %

The ratio of the highest to the lowest probability is about 1.2 × 10\ :sup:`8`. The two smallest values round to the same number in the table. The distribution is more useful for choosing a shortlist.

.. code-block:: text

   p >= 0.1       2 sites   (0.3 %)
   p >= 0.01     32 sites  (5.4 %)
   p >= 0.001   146 sites  (24.4 %)
   median         3.7e-05

Half the sites have a predicted probability of being closed of approximately 0.99997 or higher. The 3′ UTR contains the third most accessible site and the two least accessible sites. The location of the approved siRNA in that UTR does not make the entire UTR accessible.

How siRNA sequence filters change the shortlist
-----------------------------------------------

For this comparison the filter keeps sites with 30–52 per cent GC, no run of four identical bases, an A or U at the guide 5′ end and a G or C at its 3′ end. The terminal bases are a simple proxy for asymmetry, not a calculation of terminal duplex stability. Seed matches and transcriptome specificity remain to be checked separately.

The filter keeps 45 of 598 sites. Here is where they fall when all sites are ranked by accessibility, with rank 1 assigned to the highest probability.

.. code-block:: text

   median accessibility rank of the 45 filtered sites   221 of 598
   filtered sites in the less accessible half             15 of 45
   top-20 accessible sites that survive the filter        2 of 20

Across the 598 sites the correlation between GC content and log10 accessibility is −0.42. Six of the twenty sites with the lowest GC content reach the most accessible fifth. GC content alone explains under a fifth of the variation in log accessibility in this example. The filter and the accessibility calculation answer different questions.

The combination was developed in this group in `Tafer et al. <https://doi.org/10.1038/nbt1404>` (2008), which examined target site accessibility and siRNA efficacy and incorporated accessibility into RNAxs. The filter here is a transparent illustration of sequence selection. It does not reproduce the complete RNAxs scoring model.

Why folding the CDS alone changes ASO target accessibility
----------------------------------------------------------

A project may have the CDS in a file and little else. Folding nt 27–470 on its own removes potential pairing partners in the UTRs. The same 19-mers then receive different probabilities.

.. code-block:: text

   rank in CDS alone   site       p alone   p in transcript   inflation
                   1   424-442     0.5392            0.1200       4.5 x
                   2    34-52      0.4873            0.1150       4.2 x
                   3    33-51      0.4230            0.0902       4.7 x
                   4    32-50      0.3448            0.0652       5.3 x
                   5    31-49      0.2195            0.0363       6.0 x
                   7    30-48      0.0872            0.0121       7.2 x

The six sites shown appear about four to seven times more open in the isolated CDS. Only seven of its twenty highest ranked sites are in the top twenty of the full transcript. For the isolated 3′ UTR the overlap is five of twenty. These comparisons use transcript coordinates after mapping the shorter sequences back to the reference.

Use the complete annotated transcript where possible. If only a fragment is available, report its boundaries and avoid interpreting the first and last windows as though the missing sequence were present. An annotated transcript end is a biological boundary for that isoform. An arbitrary cut in a CDS is not.

RNAup adds the cost of binding an oligonucleotide
-------------------------------------------------

Opening a site costs free energy. Duplex formation can compensate for that cost. RNAup estimates the interaction using the approach of `Mückstein et al. <https://doi.org/10.1093/bioinformatics/btl024>` (2006). With `-b` it includes the opening contributions of both RNAs. The default RNA parameters describe RNA:RNA interactions, so the gapmer caveat below matters when interpreting the totals.

The script below writes `target_and_guide.fa` with the full TTR sequence followed by reverse complements of twelve selected 19-mer sites. The sites are a comparison panel, including candidates that fail the sequence filter. They are not an exhaustive set of sites above the accessibility threshold.

.. code-block:: bash

   python3 scan.py
   RNAup -b -o --interaction_first -w 25 < target_and_guide.fa > up.txt

Save the Python code at the end of this post as `scan.py` before running these commands. RNAup can report a shorter optimal interaction within a proposed site. The coordinates in the table name the designed 19-mers, and the energies are those of the predicted interactions. Energies are in kcal/mol.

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

The opening column is the target contribution. The total also includes the guide opening contribution printed by RNAup, with rounding in the displayed values. For 424–442 it is 0.07 kcal/mol, and for 399–417 it is about 1.73. The latter site ranks sixtieth by full-site accessibility and second by total energy in this panel. Its 63.2 per cent GC would exclude it under the sequence filter above.

For 537–555 the full-transcript accessibility rank is 12. It is fourth by accessibility and eleventh by total energy in the panel. Its low GC limits the predicted duplex gain. Even 493–511, which ranks 597th of 598 by accessibility, gives an RNAup total of −27.16 kcal/mol with the specified guide. A favourable total alone does not establish that the site can be reached on the timescale of an experiment.

Gapmer ASO design changes the length and the duplex model
---------------------------------------------------------

A gapmer recruits RNase H to a DNA:RNA heteroduplex. Gapmers commonly span 16–20 nt. With the same local folding settings, the best site becomes less likely to be fully open as the requested stretch grows.

.. code-block:: text

   length 16   best site p = 0.2212    67 sites with p >= 0.01
   length 18   best site p = 0.1391    42 sites with p >= 0.01
   length 20   best site p = 0.0900    25 sites with p >= 0.01

For a gapmer, the contiguous DNA gap matters to RNase H recruitment. A whole-oligo opening probability is a stringent screen. One can also examine the gap length at its actual position within the proposed heteroduplex. Accessibility of the gap alone leaves the cost of opening the wings unresolved.

The target opening term is a property of the RNA model. The RNA:RNA hybridisation term in this run approximates a DNA:RNA duplex poorly, and modified wings introduce further differences. The standard parameter set used here does not describe the chemistry of a particular LNA or other modified gapmer. Use the totals as a model-dependent comparison and avoid treating them as measured affinities.

What the accessibility calculation leaves open
----------------------------------------------

The model uses equilibrium thermodynamics at 37 °C. Cellular transcripts fold during transcription and interact with proteins absent from this calculation. Alternative ends and splice forms change the input sequence. Local folding also excludes pairs beyond the chosen span.

Where a decision rests on one site, examine sensitivity to the window and span and, where available, use probing data as constraints. The :link-flat:`SHAPE tutorial <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>` describes the use of reactivities in folding. Compare constrained and unconstrained estimates at the site. Delivery, backbone chemistry and off-target activity still require separate assessment.

The order of work for a target-site shortlist
---------------------------------------------

Take the complete transcript and record its accession and version. Compute the unpaired probabilities for the intended guide length with the chosen span and window. Apply the sequence and specificity filters to the resulting candidates, keeping the reason for each exclusion.

For survivors, inspect the RNAup interaction coordinates and energy components. Carry two or three sites from different regions into synthesis where the project allows it. The ranking is a hypothesis about which sites to test. Record the transcript and folding settings alongside the experimental results.

.. container:: m-col-t-10 m-center-t m-col-s-10 m-center-s m-col-m-6 m-right-m

   .. frame:: Accessibility assessment

      For a commissioned assessment of binding site accessibility in gapmer, ASO or siRNA design, RNA Forecast describes the scope of its
      `target site accessibility assessment <https://rnaforecast.com/target-site-accessibility/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=aso-accessibility&utm_content=sirna-aso-target-sites>`.

Reproducing the TTR site comparisons
------------------------------------

Save the following as `scan.py` in the directory containing `ttr.fa`. It uses the same default model settings as the local folding command. The matrix returned by the Python binding is indexed by the start position in this script's helper, which explicitly converts from the transcript coordinates used above. The selected RNAup panel is written in the order shown in the energy table.

.. code-block:: python

   from pathlib import Path
   import math
   import statistics as stats
   import RNA

   assert RNA.__version__ == "2.8.0"
   seq = "".join(
       line.strip() for line in Path("ttr.fa").read_text().splitlines()
       if line.strip() and not line.startswith(">")
   ).upper().replace("T", "U")
   assert len(seq) == 616 and set(seq) <= set("ACGU")

   def revcomp(s):
       return s.translate(str.maketrans("ACGU", "UGCA"))[::-1]

   def accessibility(s, length):
       # pfl_fold_up returns probabilities indexed by end position.
       matrix = RNA.pfl_fold_up(s, 21, 240, 120)
       return [matrix[start + length - 1][length]
               for start in range(1, len(s) - length + 2)]

   p = accessibility(seq, 19)
   starts = range(1, len(p) + 1)
   sites = {i: seq[i-1:i+18] for i in starts}
   gc = {i: 100 * sum(b in "GC" for b in sites[i]) / 19
         for i in starts}
   ordered = sorted(starts, key=lambda i: -p[i-1])
   rank = {i: r for r, i in enumerate(ordered, 1)}
   for cutoff in (0.1, 0.01, 0.001):
       print("threshold", cutoff, sum(v >= cutoff for v in p))
   print("median", stats.median(p))
   print("range ratio", max(p) / min(p))

   def passes(i):
       guide = revcomp(sites[i])
       return (30 <= gc[i] <= 52
               and not any(b * 4 in guide for b in "ACGU")
               and guide[0] in "AU" and guide[-1] in "GC")

   kept = [i for i in starts if passes(i)]
   print("kept", len(kept))
   print("median rank", stats.median(rank[i] for i in kept))
   print("lower half", sum(rank[i] > 299 for i in kept))
   print("top 20 kept", sum(rank[i] <= 20 for i in kept))
   print("GC/log(p) correlation",
         stats.correlation([gc[i] for i in starts],
                           [math.log10(v) for v in p]))
   low_gc = sorted(starts, key=lambda i: gc[i])[:20]
   print("lowest GC in top fifth", sum(rank[i] <= 119 for i in low_gc))

   for begin, end in ((27, 470), (471, 616)):
       sub = accessibility(seq[begin-1:end], 19)
       order = sorted(range(len(sub)), key=lambda j: -sub[j])
       mapped = [begin + j for j in order[:20]]
       print("overlap", begin, len(set(mapped) & set(ordered[:20])))
       if begin == 27:
           for j in (0, 1, 2, 3, 4, 6):
               pos = begin + order[j]
               print(j + 1, pos, round(sub[order[j]], 4),
                     round(p[pos-1], 4),
                     round(sub[order[j]] / p[pos-1], 1))

   for length in (16, 18, 20):
       values = accessibility(seq, length)
       print("length", length, "best", round(max(values), 4),
             "count >= 0.01", sum(v >= 0.01 for v in values))

   panel = [424, 399, 34, 334, 367, 121, 583, 275, 2, 512, 537, 301]
   with open("target_and_guide.fa", "w") as out:
       out.write(">TTR\n" + seq + "\n")
       for i in panel:
           out.write(f">guide_{i}\n{revcomp(sites[i])}\n")
           print(i, "GC", round(gc[i], 1), "p", round(p[i-1], 4),
                 "rank", rank[i])

Further reading
---------------

- :link-flat:`RNAplfold tutorial: accessibility and opening energy on long RNAs <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`, the parameters and the `_lunp` file.
- :link-flat:`RNA secondary structure prediction <{filename}/rna-structure-prediction.rst>`, the ensemble model and its assumptions.
- Mückstein U, Tafer H, Hackermüller J, Bernhart SH, Stadler PF, Hofacker IL. Thermodynamics of RNA–RNA binding. *Bioinformatics* 22:1177–82 (2006). doi:10.1093/bioinformatics/btl024.
- Lange SJ, Maticzka D, Möhl M, Gagnon JN, Brown CM, Backofen R. Global or local? Predicting secondary structure and accessibility in mRNAs. *Nucleic Acids Res.* 40:5215–26 (2012). doi:10.1093/nar/gks181.
- Tafer H, Ameres SL, Obernosterer G, Gebeshuber CA, Schroeder R, Martinez J, Hofacker IL. The impact of target site accessibility on the design of effective siRNAs. *Nat Biotechnol* 26:578–83 (2008). doi:10.1038/nbt1404.

