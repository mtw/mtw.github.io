SHAPE and chemical probing data in RNA structure prediction
###########################################################

:date: 2026-10-19
:modified: 2026-10-31
:tags: ViennaRNA; SHAPE; RNA structure prediction; tools
:category: howto
:section: guides
:bridge: rna
:slug: How-to-Interpret-SHAPE-and-Chemical-Probing-Data-for-RNA-Structure-Decisions
:feedback: guide
:title: SHAPE and chemical probing tutorial: folding with reactivities in RNAfold
:summary: How SHAPE reactivities go into RNAfold, what the three methods in ViennaRNA do with them, and what probing data change in a prediction and what they do not. Worked example with yeast tRNA-Phe, all commands included.
:description: How to use SHAPE and chemical probing reactivities in RNAfold: the input format, the Deigan, Zarringhalam and Washietl methods, and what the data change.
:social_image: {static}/static/og-shape-probing-data-1200x630.png

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   :link-flat:`ViennaRNA in practice <{filename}/rna-structure-prediction.rst>`, a series of tutorials. :link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>` · SHAPE and chemical probing data (this post) · :link-flat:`RNAplfold and accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` · :link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>` · :link-flat:`siRNA and ASO target sites <{filename}/blog/2026-12-23-sirna-aso-target-site-accessibility.rst>` · :link-flat:`RNAfold web server <{filename}/blog/2026-12-29-rnafold-web-server.rst>`

Chemical probing experiments such as SHAPE give one reactivity number per nucleotide, and the
question I get asked most often is how these numbers go into RNAfold, and what
they actually do to a prediction. This post is a hands-on answer, using yeast tRNA-Phe as
an example. I go through the three approaches to fold with probing data in ViennaRNA. All commands below were run with ViennaRNA 2.7.2.

What SHAPE measures
-------------------

SHAPE (selective 2'-hydroxyl acylation analyzed by primer extension) uses a reagent that
modifies the 2'-OH of flexible nucleotides. Nucleotides in a helix are modified rarely, whereas
nucleotides in loops, bulges and unstructured regions are modified more frequently. Reverse transcription
stops at the modified positions, and counting the stops gives a reactivity for every
nucleotide, usually normalized such that most values fall between 0 and about 2.

Two things about these numbers matter for what follows. The first is that a reactivity is
not a pairing state, i.e. a low value means the nucleotide is constrained somehow, not
that it pairs with a particular partner. Conversely, a high value indicates nucleotide
flexibility, which is true for unpaired bases but also for bases
in weak or dynamic pairs and at helix ends. The values are also noisy, on a scale that
depends on the experiment. For these reasons ViennaRNA turns the reactivities into pseudo
energy terms, which leaves every base pair open to the folding algorithm. Technically,
this is achieved through so-called soft constraints. The three methods implemented in
:link-flat:`RNAfold <https://viennarna.readthedocs.io/latest/usage/man/RNAfold.html>`
and the :link-flat:`ViennaRNA Package <https://www.tbi.univie.ac.at/RNA/>` differ
in how exactly they do that.

The tRNA example
----------------

Put the sequence of yeast tRNA-Phe in a FASTA file ``tRNA.fa``:

.. code-block:: text

   >tRNA-Phe
   GCGGAUUUAGCUCAGUUGGGAGAGCGCCAGACUGAAGAUCUGGAGGUCCUGUGUUCGAUCCACAGAAUUCGCACCA

``RNAfold -p`` gives the MFE structure together with the ensemble properties:

.. code-block:: bash

   RNAfold -p --noPS < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-22.40)
   (((((({...,(({{{{,({.,,,,.||,||}}},.,.||||..||||,,{{{...,,}}}})))))))))).... [-24.13]
   (((((((.....(((................)))...............................))))))).... { -3.01 d=16.21}
    frequency of mfe structure in ensemble 0.060652; ensemble diversity 23.38

The first line is the MFE cloverleaf structure. The second line gives the ensemble
free energy, with symbols that code the pair probabilities. The third line gives the centroid
structure of the ensemble. The last line says that the MFE structure has a
frequency of only 6% in the Boltzmann ensemble, and an ensemble diversity of 23. This
is huge for a 76 nt RNA, indicating that the energy model considers many alternative structures.
This is the situation in which probing data are most informative.
Note that ``-p`` also writes the dot plot ``tRNA-Phe_dp.ps`` with all pair probabilities.
``--noPS`` only suppresses the structure drawing. I will use that dot plot further below.

The probing data input format
-----------------------------

RNAfold expects one line per nucleotide with position (1-based), nucleotide and
reactivity:

.. code-block:: text

   1 G 0.15
   2 C 0.24
   3 G 0.24
   4 G 0.05
   5 A 0.13
   ...

Positions without data can be omitted, in which case RNAfold has no information for them.
Note that the ViennaRNA tools expect reactivities as shown in the example. Whatever your
probing pipeline produces, a few ``sed`` or ``awk`` lines bring it into this form.

A word on the data used here: I do not have a SHAPE profile for this particular sequence,
and this post is about demonstrating general functionality, not about a specific experiment.
The profile I use
is therefore synthetic: I took the known cloverleaf and assigned uniformly random
reactivities between 0.7 and 1.6 to unpaired positions and between 0 and 0.25 to paired
positions. Real data are noisier, in particular at helix ends. The behavior of the
programs is the same for real data, the numbers are not. The profile used below is the file
:link-flat:`tRNA-Phe.shape <{static}/files/tutorials/tRNA-Phe.shape>`, which you can save
as ``tRNA.shape`` to run the commands.

Method D (Deigan): pseudo energies for stacked pairs
----------------------------------------------------

.. code-block:: bash

   RNAfold --noPS --shape=tRNA.shape --shapeMethod=D < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-48.64)

This is the default method, in which each reactivity *r* is converted into a pseudo energy
ΔG(r) = m · ln(r + 1) + b with m = 1.8 and b = −0.6 kcal/mol (Deigan et al. 2009).
This term is added for every nucleotide that is part of a stacked pair. Low reactivities
give a negative contribution, i.e. a bonus for pairing, high reactivities a penalty.
The folding recursions inside ViennaRNA stay the same, only the energies change.

Note that the energy printed, −48.64, is not a bona fidae free energy anymore. It contains the
pseudo energies and must not be compared with the −22.40 of the unconstrained prediction.
The structure is the same cloverleaf as before, so the data did not change the MFE
prediction at all. What they did change becomes visible with the partition function:

.. code-block:: bash

   RNAfold -p --noPS --shape=tRNA.shape --shapeMethod=D < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-48.64)
   (((((((..((((........)))).(((((.....,.))))).....(((((.......)))))))))))).... [-49.07]
   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... {-48.64 d=0.56}
    frequency of mfe structure in ensemble 0.49869; ensemble diversity 0.88

Before: MFE frequency 0.06, diversity 23.4, a centroid with three inner base pairs. After: MFE
frequency 0.50, diversity 0.88, and the centroid is the cloverleaf. In the dot plot, 20 of
the 21 cloverleaf pairs now have a probability above 0.98. The base pair of positions 49-65,
the closing pair of the T stem next to the multiloop, is the exception at 0.97.
The data did not move the prediction, they removed the alternatives.

Slope and intercept can be changed, e.g. ``--shapeMethod="Dm1.9b-0.7"``, or individually
(``"Dm1.9"``, ``"Db-0.7"``). A larger slope gives the data more weight relative to the
energy model. I would leave the defaults alone unless you have calibrated your own
experiment. They were fitted for normalized reactivities on a 0–2 scale, so data on a
different scale should be rescaled rather than compensated with m.

Where a project has probing data and a decision hanging on them, the same reading of one
dataset is offered as an RNA structure review at `rnaforecast.com/structure-review <https://rnaforecast.com/structure-review/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=structure-review&utm_content=shape-probing-early>`__.


Method Z (Zarringhalam): penalize deviations from the data
----------------------------------------------------------

.. code-block:: bash

   RNAfold --noPS --shape=tRNA.shape --shapeMethod=Z < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-14.30)

Here the reactivities are first converted into probabilities of being unpaired, and the
recursion is penalized for every nucleotide whose predicted state deviates from that
probability. The weight of the penalty is β, default 0.89, set with
``--shapeMethod="Zb0.8"``. The conversion from reactivity to probability is selected with
``--shapeConversion``: the default ``O`` fits a linear model to the log reactivities,
``C0.25`` calls everything above 0.25 unpaired, and ``S`` skips the conversion if the
file already contains unpaired probabilities. For our profile the result is again the
cloverleaf, with an energy that includes penalty terms and is not a free energy. With
``-p``, the MFE frequency is 0.88 and the diversity 0.27, i.e. on this clean profile Z
narrows the ensemble even more than D.

Method W (Washietl): a perturbation vector
------------------------------------------

The W method works differently. It does not convert reactivities on the fly, but expects a
*perturbation vector*, a small energy correction per nucleotide, chosen such that the
predicted unpaired probabilities match the data as well as possible while the energy
model is changed as little as possible. This vector is computed with
:link-flat:`RNApvmin <https://viennarna.readthedocs.io/latest/usage/man/RNApvmin.html>`, which
solves the corresponding optimization problem (progress goes to stderr, the vector to
stdout):

.. code-block:: bash

   RNApvmin tRNA.shape < tRNA.fa > tRNA.pv
   RNAfold --noPS --shape=tRNA.pv --shapeMethod=W < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-24.44)

For our profile the corrections are between about −0.2 and +0.15 kcal/mol, most of them
much smaller, and RNAfold gives the cloverleaf with an energy close to the thermodynamic
one. The minimization in ``RNApvmin`` does not end in exactly the same vector on repeated
runs, so expect the second decimal to differ. In three runs I got −24.44 to −24.55. With
``-p`` the MFE frequency is about 0.33 and the diversity between 8 and 9, so W is the
least invasive of the three methods here. If you pass raw reactivities to ``--shapeMethod=W`` by
mistake, RNAfold reads them as energies and the result is unusable. The structure then has
nothing to do with the data, which makes the error easy to spot.

As for the choice between them, D is the default, the fastest and the most widely used. Z and W are useful
to see how much the result depends on the way the data enter the model. If all three
agree, the conclusion does not depend on this choice. If they disagree, the data are not
decisive for that region.

What the data (do not) change
-----------------------------

Three small experiments show what probing data do and what they do not do.

**Partial data** is the first case: assume only the anticodon loop, positions 32–38, was probed:

.. code-block:: bash

   awk '$1>=32 && $1<=38' tRNA.shape > partial.shape
   RNAfold -p --noPS --shape=partial.shape --shapeMethod=D < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-22.40)
   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... {-22.40 d=4.75}
    frequency of mfe structure in ensemble 0.223517; ensemble diversity 7.95

The MFE structure is unchanged, and so is its energy, because the seven probed positions lie in
the anticodon loop, they are unpaired in this structure, and method D adds its term only
to nucleotides in a stacked pair. The ensemble, however, does change. The MFE
frequency rises from 0.06 to 0.22 and the diversity falls from 23.4 to 7.9, because the
high reactivities penalise every alternative structure that would pair these seven
positions. Seven measurements that merely confirm what the model already predicted still
remove a large part of the ensemble. Probing data act only where they exist, but they act
on every structure, not only on the one the model prefers.

**Contradicting data** is the second case: now set the reactivities of positions 1–7, the 5' side of the
acceptor stem, to 1.2, as if these nucleotides had been found flexible:

.. code-block:: bash

   awk '{ if ($1<=7) printf "%d %s 1.20\n", $1, $2; else print }' tRNA.shape > contra.shape
   RNAfold -p --noPS --shape=contra.shape --shapeMethod=D < tRNA.fa

.. code-block:: text

   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... (-34.29)
   (((({{...((((........)))).(((((.....,.))))).....(((((.......))))),}})))).... [-35.46]
   ((((((...((((........)))).(((((.......))))).....(((((.......))))).)))))).... {-34.07 d=2.18}
    frequency of mfe structure in ensemble 0.149346; ensemble diversity 3.04

The MFE structure is still the cloverleaf, because a penalty of about 0.8 kcal/mol for every
stack one of the nucleotides 1–7 takes part in is not enough to break a stem of seven
pairs, three of them GC. The ensemble, however, has
changed a lot. The MFE frequency drops from 0.50 to 0.15, the diversity rises from 0.88
to 3.0, and the centroid has lost the pair 7-66. In the dot plot the acceptor stem pairs
now have probabilities of 0.96, 0.97, 0.93, 0.73, 0.64, 0.53 and 0.31 from the outside
in, down from 0.99 or better, while the three other stems stay at 1.00.
:link-flat:`RNAsubopt <https://viennarna.readthedocs.io/latest/usage/man/RNAsubopt.html>` shows the
alternatives the data have pulled up:

.. code-block:: bash

   RNAsubopt -e 0.5 --shape=contra.shape --shapeMethod=D < tRNA.fa

.. code-block:: text

   >tRNA-Phe [50]
   GCGGAUUUAGCUCAGUUGGGAGAGCGCCAGACUGAAGAUCUGGAGGUCCUGUGUUCGAUCCACAGAAUUCGCACCA -34.29   0.50
   (((......((((........)))).(((((.......))))).....(((((.......)))))....))).... -33.95
   ((((((...((((........)))).(((((.......))))).....(((((.......))))).)))))).... -34.07
   (((((((..((((........)))).(((((.......))))).....(((((.......)))))))))))).... -34.29
   (((((((..((((........)))).((((((....).))))).....(((((.......)))))))))))).... -33.99

A structure with only the three GC pairs of the acceptor stem is 0.34 kcal/mol above the
optimum, while without the data it is 3.5 kcal/mol above. With soft constraints, data and
energy model pull in different directions, which shifts the probabilities well before it
changes the structure. If you look at the MFE structure alone
you miss this completely. A larger slope, ``--shapeMethod="Dm2.6b-0.8"``, removes the
acceptor stem from the MFE structure altogether. If you want to force positions to be
unpaired, use hard constraints (``RNAfold -C``), which is a different question.

**Consistent data** is the third case, the one shown above with the full profile and the common
case with good data on a well-folded RNA: the structure stays, the alternatives disappear
from the ensemble. Instead of "the MFE structure with 6% support" you get "the MFE
structure with half the ensemble behind it and 20 of 21 pairs above 0.98". That is a
statement you can base an experiment on.

Probing data from cells and from mutational profiling
-----------------------------------------------------

The reactivities above come from the classical readout, in which reverse transcription
stops at a modified nucleotide and the stops are counted. Most data produced today come
from mutational profiling (SHAPE-MaP, Siegfried et al. 2014), where the reverse
transcriptase reads through the adduct and records it as a mismatch in the cDNA, such
that the mutation rate at a position, corrected for the rate in an untreated control,
becomes the reactivity. One library covers a long RNA or a whole transcriptome, and one
molecule contributes several modification sites, hence the method is also applicable to
RNAs of low abundance when combined with targeted amplification. ShapeMapper (Busan and
Weeks 2018) turns the sequencing reads into a reactivity profile, and a few ``awk`` lines
turn that profile into the three-column format above.

The same readout is used in living cells, where reagents that pass membranes, i.e. NAI,
its azide derivative NAI-N3 (icSHAPE, Spitale et al. 2015) and 2A3 (Marinus et al. 2021),
modify the RNA inside the cell, and DMS-MaPseq (Zubradt et al. 2017) does the same with
dimethyl sulfate, which reports on adenosines and cytidines only. For RNAfold the
difference between an in vitro and an in-cell profile is invisible, the file format is
the same and so is the calculation. What differs is the interpretation, in three respects.

- In-cell reactivities report on the RNA together with everything bound to it. A
  nucleotide protected by a protein, a ribosome or a ligand appears as unreactive, and
  the folding algorithm takes that as evidence for pairing, although nothing in the
  energy model describes the protein. Comparing an in-cell with an in vitro profile of
  the same RNA (the "structural imprint" of Spitale et al.) separates the two effects,
  folding each profile on its own does not.
- A profile with data for A and C only, as from DMS, leaves the other half of the
  sequence without information. This is exactly the situation of the partial-data
  experiment above, i.e. the pseudo energies act on the probed positions and the
  thermodynamic model alone decides the rest. A DMS-guided prediction that looks almost
  identical to the unconstrained one is often just that.
- Positions with insufficient read depth or a high background rate must be removed
  from the file rather than set to zero. A reactivity of zero is a strong statement in
  method D (it contributes the full bonus *b* for every stack the nucleotide takes
  part in), whereas an omitted position contributes nothing. ShapeMapper flags such
  positions, and the filter belongs in the ``awk`` step that produces the RNAfold
  input.

In practical terms, in-cell and MaP data are normalized and used like any other
profile, with somewhat lower signal to noise than a clean in vitro experiment. The
pseudo energy parameters of the D method, which were fitted on RT-stop data, are used
unchanged by most groups.

A published case with SHAPE-MaP data in vitro and in Jurkat cells is described in
:link-flat:`IL-2 mRNA structure and antisense targeting of the 5′ UTR <{filename}/blog/2026-12-23-druggable-structure-il2-5utr.rst>`.

Practical notes
---------------

- Normalize reactivities before use (the usual 2–8% rule, or whatever your pipeline
  does) and look at the distribution. A profile with almost all values near zero, or with
  a long tail above 3, tells you something about the experiment rather than the RNA.
- Reactivities measured in cells report on the RNA in its cellular context, with bound
  proteins, ribosomes and ions. Folding such data with a model of the naked RNA is
  legitimate, but the result describes what a protein-free RNA with these constraints
  would do, not the structure in the cell.
- Always run the partition function with the data. The MFE structure alone hides the
  main effect, which is on the probabilities.
- Report which method and parameters you used. The energies are not comparable across
  methods or with unconstrained folding.
- Keep the comparison to the unconstrained prediction. The regions where the data changed
  the structure are the regions where the thermodynamic model was uncertain. These are
  also the regions where your conclusion rests on the experiment, and where a second
  experiment is most informative.

What each of these mistakes costs a project, in months and in experiments, is worked
out in :link-flat:`What a wrong RNA structure costs <{filename}/blog/2026-11-15-what-a-wrong-rna-structure-costs.rst>`.

Deciding which experiment to run, and how far a constrained prediction can be trusted, is
covered in :link-flat:`ViennaRNA training from the developers <{filename}/blog/2026-10-28-viennarna-training-workshops-2027.rst>`,
which starts with two online cohorts in February 2027.

Reconciling probing data with a prediction for one molecule, and writing down which
helices the data support and which they leave open, is offered as a commissioned
assessment at `rnaforecast.com/structure-review <https://rnaforecast.com/structure-review/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=structure-review&utm_content=shape-probing>`__.

Further reading
---------------

- Lorenz R, Luntzer D, Hofacker IL, Stadler PF, Wolfinger MT. SHAPE directed RNA folding.
  *Bioinformatics* 32:145–147 (2016). doi:10.1093/bioinformatics/btv523. The
  implementation of the three methods in ViennaRNA and their comparison; on this site:
  :link-flat:`SHAPE directed RNA folding <{filename}/blog/2015-09-02-SHAPE-directed-RNA-folding.rst>`.
- Lorenz R, Wolfinger MT, Tanzer A, Hofacker IL. Predicting RNA secondary structures from
  sequence and probing data. *Methods* 103:86–98 (2016). doi:10.1016/j.ymeth.2016.04.004;
  on this site: :link-flat:`Predicting RNA structures from sequence and probing data <{filename}/blog/2016-07-01-Predicting_RNA_Structures_from_Sequence_and_Probing_Data.rst>`.
- Deigan KE, Li TW, Mathews DH, Weeks KM. Accurate SHAPE-directed RNA structure
  determination. *Proc Natl Acad Sci USA* 106:97–102 (2009).
- Zarringhalam K, Meyer MM, Dotu I, Chuang JH, Clote P. Integrating chemical footprinting
  data into RNA secondary structure prediction. *PLoS ONE* 7:e45160 (2012).
- Washietl S, Hofacker IL, Stadler PF, Kellis M. RNA folding with soft constraints:
  reconciliation of probing data and thermodynamic secondary structure prediction.
  *Nucleic Acids Res* 40:4261–4272 (2012).
- Siegfried NA, Busan S, Rice GM, Nelson JAE, Weeks KM. RNA motif discovery by SHAPE and
  mutational profiling (SHAPE-MaP). *Nat Methods* 11:959–965 (2014).
- Busan S, Weeks KM. Accurate detection of chemical modifications in RNA by mutational
  profiling (MaP) with ShapeMapper 2. *RNA* 24:143–148 (2018).
- Spitale RC, Flynn RA, Zhang QC, Crisalli P, Lee B, Jung JW, Kuchelmeister HY, Batista PJ,
  Torre EA, Kool ET, Chang HY. Structural imprints in vivo decode RNA regulatory
  mechanisms. *Nature* 519:486–490 (2015).
- Zubradt M, Gupta P, Persad S, Lambowitz AM, Weissman JS, Rouskin S. DMS-MaPseq for
  genome-wide or targeted RNA structure probing in vivo. *Nat Methods* 14:75–82 (2017).
- Marinus T, Fessler AB, Ogle CA, Incarnato D. A novel SHAPE reagent enables the analysis
  of RNA structure in living cells with unprecedented accuracy. *Nucleic Acids Res*
  49:e34 (2021).
