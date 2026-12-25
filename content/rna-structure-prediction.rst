RNA secondary structure prediction
##################################
:slug: rna-structure-prediction
:title: RNA secondary structure prediction: what it computes and when to trust it | Michael T. Wolfinger
:summary: What a secondary structure prediction with the ViennaRNA Package actually computes, why the single structure the programs print by default is one member of an ensemble and often a small one, what experimental probing data change and what they do not, and where the method stops being the right tool. With the tutorials on this site in reading order.
:description: What RNA secondary structure prediction computes, what the ensemble adds to a single structure, what probing data change, and where the method stops.
:hero_eyebrow: Guides
:hero_title: RNA secondary structure prediction
:date: 2026-10-31
:modified: 2026-10-31

.. role:: link-flat(link)
  :class: m-flat m-text

.. role:: link-flat-strong(link)
  :class: m-flat m-text m-strong

Whenever it comes to RNA secondary structure prediction, the practical question is
seldom which program to run. It is what the output means once it is there, and how much
of a downstream decision it can be asked to carry. A prediction is cheap to produce and
easy to over-read, which is where most of the trouble starts.

This page sets out what a secondary structure prediction computes, what the ensemble adds
to the single structure that the programs print by default, what experimental probing data
change, and where the method stops being the right tool. The tutorials that work each of
these through with complete commands are listed further down, together with the papers to
cite. Everything here uses the
:link-flat:`ViennaRNA Package <https://www.tbi.univie.ac.at/RNA/>`, of which I am a
co-developer.

What a prediction computes
==========================

Energy directed folding, as implemented in ``RNAfold`` and the other programs of the
package, computes the structure of lowest free energy under the
:link-flat:`nearest neighbour model <{filename}/glossary.rst#nearest-neighbor-model>`. That
model is a table of free energies for small structural motifs, i.e. base pair stacks,
hairpin loops, interior loops and multi loops, measured in UV melting experiments. Under
the simplifying assumptions that make the dynamic programming possible, in particular the
exclusion of :link-flat:`pseudoknots <{filename}/glossary.rst#pseudoknot>` and base
triples, the structure of lowest energy can be computed exactly in cubic time.

On RNAs whose structure is known, this reproduces about two thirds of the base pairs on
average. The figure has moved very little across successive revisions of the energy
parameters, which says that the limiting factor is the model itself rather than the
precision of the melting experiments. A prediction is therefore a hypothesis of a
particular kind, i.e. the best structure under assumptions that are known to be
incomplete.

Why a single structure is not the answer
========================================

The algorithms that produce the minimum free energy structure also produce the
:link-flat:`partition function <{filename}/glossary.rst#partition-function>`, and from it
the probability of every base pair at equilibrium. This matters because the
:link-flat:`MFE structure <{filename}/glossary.rst#mfe>` is one member of an ensemble that
is usually very large, and its share of that ensemble is usually small.

An example shows the size of the effect. For the first 400 nucleotides of a real viral
genome, the MFE structure has a probability of 0.015 percent in its own ensemble, while
the five stem loops that probing experiments established in that region are all present
in it. Both statements hold at once. The structure is right about the parts that have been
measured and is, taken as a whole, one arrangement among millions.

Three outputs make the ensemble readable without looking at all of it. The pair
probabilities say which helices are well supported and which are one option among many.
The centroid structure is the one closest to the ensemble as a whole. The structure of
maximum expected accuracy maximises the expected number of correct pairs. Where the three
agree, the prediction is as good as the method gets, and where they disagree the
disagreement is itself the result, which
:link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>`
works through on a worked example.

What probing data change
========================

Chemical probing measures, for every nucleotide, how accessible it was in solution.
SHAPE, DMS and related experiments produce a reactivity per position, and ViennaRNA folds
those reactivities in as :link-flat:`soft constraints <{filename}/glossary.rst#soft-constraints>`,
i.e. as pseudo energies added to the model rather than as pairs forced open or shut. Three conversions are implemented, after
Deigan, Zarringhalam and Washietl, and they differ in what they assume about the relation
between reactivity and pairing.

The effect is more interesting than it first appears. Probing data often leave the MFE
structure unchanged while altering the ensemble underneath it considerably, e.g. by
raising the frequency of the MFE structure from a few percent to a half. The structure
one reports is the same and the confidence one is entitled to is not. Data that
contradict the model behave differently again, and seeing which of the two happened
requires looking at the ensemble rather than at the structure.

Where the method stops
======================

A sequence whose family has a conserved secondary structure should be assigned to that
family with a covariance model, e.g. with Infernal against Rfam, and folded onto the
consensus structure, because a curated alignment carries evidence that no single-sequence
method has. This route is open for the classes that Rfam collects, i.e. riboswitches,
ribozymes, small nuclear and nucleolar RNAs, and the structured elements of viral
untranslated regions.

Coding RNA is the other case. An mRNA is not a member of an Rfam family, and outside the
conserved regulatory elements its local structure is not conserved across homologues in
the way a riboswitch is, so there is no consensus structure to fold onto. For those
sequences, prediction from the single sequence is the only route available, which is one
reason why the questions that arise in mRNA design are harder than they look.

Pseudoknots, base triples and the tertiary contacts that hold a folded RNA in its shape
lie outside the model entirely. Where those decide the fold, a secondary structure
prediction is the starting point of the analysis rather than its result. Long sequences
need a different question as well, since the probability of a pair between positions
thousands of nucleotides apart is not something a genome-scale fold estimates reliably,
and ``RNAplfold`` with a bounded span is the honest tool for local accessibility.

Deep learning predictors are a separate case. They report higher accuracies than energy
directed folding on the standard benchmarks and the comparison does not survive a split
that withholds whole families from training, because what such a network has learned is
largely which structures are in the databases. What this means for a new sequence is set
out in
:link-flat:`AI for RNA structure prediction <{filename}/blog/2026-10-28-deep-learning-rna-secondary-structure-prediction.rst>`.

Deciding whether a prediction can be acted on
=============================================

Four questions settle most cases, and all four are answered by output the programs
already produce.

Does the sequence belong to a family with a conserved structure, in which case the
alignment is the better evidence. How much of the ensemble does the reported structure actually occupy, which the
MFE frequency states directly. Do the pair probabilities support the specific helix the
decision depends on, rather than the structure in general. Do the centroid and the MEA
structure agree with the MFE structure in that region.

A prediction that passes all four is a reasonable basis for an experiment. One that fails
any of them is still useful, as a statement about which parts of the molecule are
determined and which are not. The failure mode worth avoiding is reading the single
printed structure as though the other three answers had been checked.

Tutorials
=========

These are written for researchers who use structure predictions in their own work, i.e. for
experimentalists and computational biologists alike. Each works through a complete example
with all commands included, so that the results can be reproduced on any computer with
ViennaRNA installed.

If ViennaRNA is not installed, start with the
:link-flat-strong:`RNAfold web server <{filename}/blog/2026-12-29-rnafold-web-server.rst>`,
which folds a sequence in the browser. It covers the same program as the first tutorial, i.e.
which of the options change the predicted structure and how to read every line and every plot
on the result page, with no terminal and nothing to install.

1. :link-flat-strong:`RNAfold tutorial: MFE, pair probabilities and ensemble output <{filename}/blog/2026-10-28-rnafold-in-practice.rst>`.
   What RNAfold writes to the terminal and to its output files, i.e. the minimum free
   energy (MFE) structure, the pair probabilities and the dot plot, the centroid and
   MEA structures, and the suboptimal structures from RNAsubopt. The example is yeast
   tRNA-Phe, and the question throughout is how to tell whether the MFE structure is
   well supported or one of many that the sequence could form.
2. :link-flat-strong:`SHAPE and chemical probing tutorial: folding with reactivities in RNAfold <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>`.
   How SHAPE reactivities go into RNAfold, the input format, what the three methods in
   ViennaRNA (Deigan, Zarringhalam and Washietl) do with the data, and what probing data
   change in a prediction and what they do not. Same tRNA, so the two tutorials can be
   read side by side.
3. :link-flat-strong:`RNAplfold tutorial: accessibility in long RNAs <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>`.
   How to compute the probability that a region is unpaired, which is what decides whether
   an siRNA, an antisense oligo or a probe can reach its target, how to read the ``_lunp``
   file, and how to choose the base pair span and the window size. The example is the Zika
   virus genome, because the question only arises for sequences too long to fold as a
   whole, and the border effect at an artificial sequence end is measured on it.

4. :link-flat-strong:`MFE vs centroid vs MEA: which RNA structure to report <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>`.
   What the three structures a single RNAfold call returns actually are, where they agree
   and where they do not, and which of them belongs in a figure. Two numbers in the output
   say whether the choice matters for a given sequence at all. The example is yeast tRNA-Phe
   again, so it can be read against the first tutorial.
5. :link-flat-strong:`Choosing siRNA and ASO target sites from the folded transcript <{filename}/blog/2026-12-23-sirna-aso-target-site-accessibility.rst>`.
   How a target site is ranked by the probability that it is open in the folded transcript,
   with RNAplfold and RNAup, and where that ranking disagrees with the sequence filters a
   design tool applies. The example is human TTR mRNA, the transcript of the approved siRNA
   and antisense drugs, and the gapmer case is worked through separately.

Before the tutorials
====================

- :link-flat-strong:`What a wrong RNA structure costs <{filename}/blog/2026-11-15-what-a-wrong-rna-structure-costs.rst>`
  (November 2026). Written for the person who signs the timesheet rather than the one
  running the program: seven ways a prediction gets acted on that did not say what it was
  taken to say, what each costs in months and experiments, and the one thing that prevents
  each. The MFE structure of the first 400 nucleotides of a real viral genome has a
  probability of 0.015 percent in its own ensemble. The five stem-loops that probing
  experiments established are all in it.

The package itself
==================

- :link-flat-strong:`ViennaRNA 2.8.0: cross-linking data, global probabilities, modified RNA <{filename}/blog/2026-11-12-viennarna-2-8-0.rst>`
  (November 2026). What the release adds, i.e. interval pairs from cross-linking
  experiments as probing input, equilibrium probabilities for base pairs, unpaired
  stretches and whole helices without a sliding window, and parameter files for
  pseudouridine and N1-methylpseudouridine inside the library. It also lists the fixes
  that change results for G-quadruplexes, modified bases and Wuchty-style ``RNAsubopt``.
- The package's own :link-flat:`documentation <https://viennarna.readthedocs.io/latest/>`,
  rebuilt as a stand-alone site in November 2026, with the man pages, the API reference
  and tutorials for eleven of the programs.

Background
==========

- :link-flat-strong:`AI for RNA structure prediction: what deep learning models learn <{filename}/blog/2026-10-28-deep-learning-rna-secondary-structure-prediction.rst>`.
  What neural networks trained on known structures compute, why the usual benchmarks
  overstate their accuracy, what a test on synthetic data revealed about their outputs,
  and what has changed since 2022.
- :link-flat-strong:`Caveats to deep learning approaches to RNA secondary structure prediction <{filename}/blog/2021-12-16-Caveats-to-deep-learning-approaches-to-RNA-secondary-structure-prediction.rst>`
  (Flamm et al., *Front Bioinform* 2022). The paper behind the explainer, with the
  synthetic data experiments.
- :link-flat-strong:`Predicting RNA secondary structures from sequence and probing data <{filename}/blog/2016-07-01-Predicting_RNA_Structures_from_Sequence_and_Probing_Data.rst>`
  (Lorenz et al., *Methods* 2016). The methods paper for the probing data support in
  ViennaRNA that the SHAPE tutorial uses.
- :link-flat-strong:`SHAPE directed RNA folding <{filename}/blog/2015-09-02-SHAPE-directed-RNA-folding.rst>`
  (Lorenz et al., *Bioinformatics* 2016). The comparison of the three methods on a set of
  RNAs with known structures.

Which ViennaRNA paper to cite
=============================

For the package as a whole the reference is the paper that describes version 2.0:

  | :link-flat-strong:`ViennaRNA Package 2.0 <https://doi.org/10.1186/1748-7188-6-26>`
  | Ronny Lorenz, Stephan H. Bernhart, Christian Höner zu Siederdissen, Hakim Tafer,
    Christoph Flamm, Peter F. Stadler, Ivo L. Hofacker
  | *Algorithms Mol. Biol.* 6:26 (2011) | :doi:`doi:10.1186/1748-7188-6-26 <https://doi.org/10.1186/1748-7188-6-26>`

Still, most programs of the package have their
own reference in addition, as do the energy parameters and the features added since 2.0,
and the man page of every program lists them, e.g. ``man RNAsubopt``, which is the
authoritative source and is kept current with each release.

Reference
=========

The :link-flat-strong:`glossary <{filename}/glossary.rst>` defines the terms used in the
tutorials, e.g. :link-flat:`MFE <{filename}/glossary.rst#mfe>`,
:link-flat:`partition function <{filename}/glossary.rst#partition-function>`,
:link-flat:`dot-bracket notation <{filename}/glossary.rst#dot-bracket>` and
:link-flat:`soft constraints <{filename}/glossary.rst#soft-constraints>`. Every entry has
its own address and can be linked directly.

Related topics
==============

Two further pages collect the research on this site by subject rather than by paper:
:link-flat-strong:`Structured RNAs in flavivirus genomes <{filename}/flavivirus-rna-structures.rst>`
on exoribonuclease-resistant RNAs and the other elements of viral untranslated regions,
and :link-flat-strong:`RNA folding kinetics and energy landscapes <{filename}/rna-folding-kinetics.rst>`
on what happens before a molecule reaches its final structure. The
:link-flat-strong:`ViennaRNA training modules and workshops <{filename}/blog/2026-10-28-viennarna-training-workshops-2027.rst>`
post sets out the sessions planned for 2027.

Questions about RNA structure prediction, or about working together?
:link-flat-strong:`Write to me <{filename}/contact.rst#write>`.
