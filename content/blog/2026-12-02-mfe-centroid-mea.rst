MFE, centroid or MEA: which RNA structure to believe
####################################################

:date: 2026-12-02
:tags: ViennaRNA; RNA structure prediction; tools
:category: howto
:section: guides
:bridge: rna
:slug: mfe-centroid-mea
:feedback: guide
:title: MFE vs centroid vs MEA: which RNA structure to report
:summary: RNAfold can return three different structures for one sequence, i.e. the minimum free energy structure, the centroid of the Boltzmann ensemble and the maximum expected accuracy structure. What each one is, why they disagree, and which to report for a given question. Worked example with yeast tRNA-Phe.
:description: MFE, centroid or MEA structure? What each one computes, why they differ, which to report, and the two numbers that say whether the choice matters.
:social_image: {static}/static/og-mfe-centroid-mea-1200x630.png

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   :link-flat:`ViennaRNA in practice <{filename}/rna-structure-prediction.rst>`, a series of tutorials. :link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>` · :link-flat:`SHAPE and chemical probing data <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>` · :link-flat:`RNAplfold and accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` · MFE, centroid or MEA (this post) · :link-flat:`siRNA and ASO target sites <{filename}/blog/2026-12-23-sirna-aso-target-site-accessibility.rst>` · :link-flat:`RNAfold web server <{filename}/blog/2026-12-29-rnafold-web-server.rst>`

A call of ``RNAfold -p --MEA`` on one sequence yields three structures that are usually
similar. In case they are not, e.g. when two structures disagree about a helix a project has
already been built on, the question arises which of the three to put in a figure.

The short answer is that the three address different questions. Two numbers in the output
tell you whether the choice matters for your sequence at all.

What each one is
----------------

The :link-flat:`minimum free energy structure <{filename}/glossary.rst#mfe>` is the single
structure with the lowest free energy under the
:link-flat:`nearest neighbour model <{filename}/glossary.rst#nearest-neighbor-model>`. This
is one structure out of an ensemble an RNA molecule populates at equilibrium, selected for being the
energetically best rather than the most representative.

The :link-flat:`centroid <{filename}/glossary.rst#centroid>` contains exactly those pairs
whose :link-flat:`probability <{filename}/glossary.rst#base-pair-probability>` in the
:link-flat:`Boltzmann ensemble <{filename}/glossary.rst#partition-function>` exceeds one
half. It is the structure with the smallest average distance to everything else in the
ensemble, so it reports what the sequence does on average rather than what it does best.

The :link-flat:`maximum expected accuracy structure <{filename}/glossary.rst#mea>` maximises
the expected number of correctly assigned positions, paired and unpaired together, given the
pair probabilities. This is typically a compromise, governed by a parameter gamma that
tells where the compromise sits. A higher gamma rewards predicted pairs and produces
a structure closer to the MFE.  A lower gamma rewards leaving positions unpaired and
moves it towards the centroid.

Which of the three belongs in a particular figure, for a particular molecule, is one of the
questions an RNA structure review answers: `rnaforecast.com/structure-review <https://rnaforecast.com/structure-review/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=structure-review&utm_content=mfe-centroid-mea-early>`__.


Why they disagree
-----------------

A pair can be in the MFE structure and absent from the centroid when it is the best single
choice but holds less than half the probability mass, which happens when several mutually
exclusive helices compete. The centroid then drops all of them and the MFE keeps one. The
reverse is rarer and comes from the same cause seen from the other side, i.e. a pair that
appears in many suboptimal structures without appearing in the best one.

The practical consequence is that the centroid is usually the sparser structure. Pairs
that only the MFE contains are the ones that should be treated   as provisional.

Which to report
---------------

For a single sequence whose structure is the object of study, report the MFE and say so,
because it is the structure that gets typically reported in the literature and the
one reviewers expect. Put the pair probabilities beside it.

For a region you intend to act on, i.e. a site to target or a helix to mutate, use the
centroid. A pair that survives the half-probability threshold is one the ensemble agrees
on, which is the claim a wet-lab decision actually needs.

For a structure that will be compared against probing data or against another prediction,
MEA is often the option of choice. Expected accuracy is the quantity those comparisons
are scored on, so the structure that maximises it is the fair candidate.

For a sequence that belongs to a known family, none of the three is the obvious choice.
Assign the sequence to the family with a covariance model and fold it onto the
consensus structure. A curated alignment beats every single-sequence prediction.
Check that first, before comparing three structures that are all answering a worse question.

The two numbers that decide whether it matters
----------------------------------------------

The last line of ``RNAfold -p`` output carries both:

.. code-block:: text

   frequency of mfe structure in ensemble 0.060652; ensemble diversity 23.38

The frequency of the MFE structure is the share of the Boltzmann weight of a particular
structure. When it is high, the ensemble is concentrated. The three structures will agree
and the choice is cosmetic. When it is low the sequence populates many structures and the
disagreement between MFE and centroid is reporting something real about the molecule.

Ensemble diversity is the average base pair distance between two structures drawn from
the ensemble. For the yeast tRNA-Phe above it is 23.38, on a 76-nucleotide sequence with 21
pairs in the MFE structure, which is a wide distribution for a molecule whose structure is shown
in every textbook. Even a tRNA does not sit in one structure in the nearest neighbour model.

A useful habit is to read those two numbers before the structures. If the MFE frequency is
of the order of a few per cent, no single structure is a complete answer and the question
"which of the three" has already been answered, i.e. none of them on its own.

What this does not settle
-------------------------

All three come from the same energy model and the same assumptions, so they share its
limits. None of them contains
:link-flat:`pseudoknots <{filename}/glossary.rst#pseudoknot>`, none accounts for modified
nucleotides unless parameters for them were supplied, and none knows what the molecule does
during transcription or inside a cell. Choosing between them is just a choice within one model.

Where the choice is load-bearing for a decision, the thing to produce is not a better single
structure but a statement of which pairs are supported, by what evidence, and what would
contradict them.

Producing that statement for one molecule, written so that it can be repeated and cited,
is offered as a commissioned assessment at
`rnaforecast.com/structure-review <https://rnaforecast.com/structure-review/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=structure-review&utm_content=mfe-centroid-mea>`__.

Further reading
---------------

- :link-flat:`RNAfold tutorial: what the output means and when it misleads <{filename}/blog/2026-10-28-rnafold-in-practice.rst>`,
  the worked example these three structures come from, with all commands.
- :link-flat:`RNA secondary structure prediction <{filename}/rna-structure-prediction.rst>`,
  what a prediction computes and when to trust it.
- Lorenz R, Bernhart SH, Höner zu Siederdissen C, Tafer H, Flamm C, Stadler PF, Hofacker IL.
  ViennaRNA Package 2.0. *Algorithms Mol Biol* 6:26 (2011). doi:10.1186/1748-7188-6-26.
