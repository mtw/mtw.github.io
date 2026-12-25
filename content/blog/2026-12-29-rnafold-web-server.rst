RNAfold web server: folding a sequence in the browser
#####################################################

:date: 2026-12-25
:tags: ViennaRNA; RNA structure prediction; tools
:category: howto
:section: guides
:bridge: rna
:slug: rnafold-web-server
:feedback: guide
:title: RNAfold web server: how to fold a sequence and read the result
:summary: The RNAfold web server folds a sequence in the browser without installing anything. What the options do, which of them change the answer, and how to read every line and every plot on the result page. Worked through on the server's own sample sequence.
:description: How to use the RNAfold web server, which of its options change the predicted structure, and how to read every line and every plot on the result page.

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   :link-flat:`ViennaRNA in practice <{filename}/rna-structure-prediction.rst>`, a series of tutorials. :link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>` · :link-flat:`SHAPE and chemical probing data <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>` · :link-flat:`RNAplfold and accessibility <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` · :link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>` · :link-flat:`siRNA and ASO target sites <{filename}/blog/2026-12-23-sirna-aso-target-site-accessibility.rst>` · RNAfold web server (this post)

The `RNAfold web server <https://rna.tbi.univie.ac.at/cgi-bin/RNAWebSuite/RNAfold.cgi>`__ folds
an RNA sequence in the browser, with no installation and no command line. It runs the same code
as the ``RNAfold`` program, so a sequence folded in the browser and the same sequence folded on
a laptop give the same numbers, as long as the settings match. Several of the checkboxes
change the predicted structure itself, which is why most of this post is about what they do.

The example below is the server's own sample sequence, the one its "sample sequence" link
pastes into the input box, so every number here can be reproduced in three clicks. It is a
transfer RNA of 74 nucleotides.

.. code-block:: text

   >test_sequence
   GGGCUAUUAGCUCAGUUGGUUAGAGCGCACCCCUGAUAAGGGUGAGGUCGCUGAUUCGAAUUCAGCAUAGCCCA

What the server does, and where its limits are
----------------------------------------------

The server predicts the secondary structure of one single stranded RNA or DNA sequence. The
current limits are 7,500 nucleotides when the partition function is computed and 10,000
nucleotides for the minimum free energy structure alone. A short sequence returns a result
page immediately. A long one is queued, and the e-mail field exists so that the server can
send the address of the result page rather than hold the browser open.

Results are deleted from the server after a few days, so anything worth keeping
has to be downloaded. The help page states plainly that the
servers provide little protection for confidential data, since anyone who guesses the address of
a result page can read it. An unpublished sequence from a project under embargo belongs in a
local installation, not in a public queue.

Pasting a sequence
------------------

The input box takes a bare sequence or FASTA, and a file in FASTA format can be uploaded
instead. Case is ignored. A DNA alphabet is accepted and T is read as U, i.e. pasting the
cDNA of the sample above returns exactly the same structure and the same energy, which is
convenient and occasionally misleading, because the energies used are the RNA parameters
unless the DNA parameter set is selected further down.

The two methods, and which one to choose
-----------------------------------------

The first choice on the page is between "minimum free energy (MFE) and partition function"
and "minimum free energy (MFE) only". The second is faster and answers a narrower question.

With the partition function switched on, the sample sequence returns this.

.. code-block:: text

   (((((((..(((.((((.(....(((((.(((((....)))).)..).))))....).)))).)))))))))). (-29.90)
   (((((((..(((.{{{{,|,,.,({({((((({(....})))}).,,,)|||,,..}.}}}),)))))))))). [-31.43]
   (((((((..(((.((((.(....(((((((..((....)).)))....))))....).)))).)))))))))). {-23.70 d=15.04}
    frequency of mfe structure in ensemble 0.0840106; ensemble diversity 19.35

Without it, only the first line is computed. The three lines and the two numbers below them are
the subject of the last section of this post, and of the
:link-flat:`MFE, centroid or MEA <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>` tutorial.
The short version is that the first line is one structure, the numbers underneath say how much
confidence that structure deserves, and switching the partition function off removes the only
evidence you have about the second question.

If the structure in question belongs to a real project rather than to a sample sequence, having
this reading done for one molecule, against a defined question, is offered as an RNA structure
review at `rnaforecast.com/structure-review <https://rnaforecast.com/structure-review/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=structure-review&utm_content=rnafold-web-server>`__.

The options that change the answer
-----------------------------------

Under "advanced folding options" there are six checkboxes. They are not cosmetic.

The option to avoid isolated base pairs is the one worth knowing about. The sample sequence is a tRNA,
and with the default settings the server does not return a cloverleaf. With isolated pairs
forbidden it does.

.. code-block:: text

   default   (((((((..(((.((((.(....(((((.(((((....)))).)..).))))....).)))).)))))))))). (-29.90)
   --noLP    (((((((..((((.........)))).(((((.......))))).....(((((.......)))))))))))). (-28.90)

The second structure is one kilocalorie per mole worse and is the structure a biochemist would
draw. Single base pairs that stack with nothing on one side are cheap in the energy model and
rare in real molecules, so forbidding them often recovers the expected fold. This single
checkbox is the most common reason a browser result and a published figure disagree.

No GU pairs at the end of helices removes a class of pair that the nearest neighbour model
treats generously. Assume RNA molecule to be circular changes the problem rather than the
settings, and on a linear sequence it is simply wrong, i.e. the sample folded as a circle
returns a different structure at −19.50 kcal/mol. G-quadruplex formation lets the algorithm
place quadruplexes, which changes nothing on a sequence without the motif, including this one.
RNAPKplex replaces the folding algorithm with one that allows a single pseudoknot, and the
standard algorithms exclude pseudoknots by construction, so this is the only way to see one.

The dangling end setting sits below these as four radio buttons, d0 to d3. It decides
whether an unpaired nucleotide next to a helix may stack against it. The default, d2, lets
every adjacent unpaired base contribute. On the sample this changes the energy from
−29.90 to −28.20 kcal/mol without changing the structure, which is the usual outcome. It is
worth knowing because energies quoted from different sources are rarely comparable unless
this setting was the same.

Temperature, salt and the energy parameters
--------------------------------------------

The energies come from measurements that were made under fixed conditions.
Temperature defaults to 37 °C and salt to 1 M, which are the package defaults
rather than anything about your experiment.

Temperature is not a small correction. The same sample sequence at 25 °C folds into a
different structure at −37.60 kcal/mol, not into the same structure with a different number.
A prediction for a molecule that works at room temperature, or in an insect vector, should
say so in the settings.

The parameter set can be switched between the Turner 2004 energies, the older Turner 1999
set, the Andronescu set and a DNA set. Changing it changes every energy downstream, so a
comparison across two predictions is only meaningful if both used the same parameters. The
DNA set exists for folding DNA, and selecting it is the difference between folding a sequence
and folding a molecule.

Folding with probing data in the browser
-----------------------------------------

The server accepts SHAPE reactivities, pasted or uploaded, and folds with them as soft
constraints. The method menu offers the Deigan, Zarringhalam and Washietl approaches, with
slope 1.9 and intercept −0.7 as defaults for the first and beta 0.8 for the second. Those
defaults are the package defaults, and they are not the values from the Deigan paper, which
used 1.8 and −0.6. For published work the values belong in the methods section whichever way
they are set.

What the three methods do, how the reactivities enter the energy model as pseudo energies, and
what probing data change about a prediction, are the subject of the
:link-flat:`SHAPE and chemical probing tutorial <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>`,
which works through the same question on a molecule whose structure is known.

Modified nucleotides
--------------------

Energy corrections can be applied for inosine, pseudouridine, dihydrouridine, N6-methyladenosine,
7-deazaadenosine and nebularine, and the modified positions can be annotated in the structure
drawings. This matters for exactly the molecules where it is easy to forget, i.e. transfer RNAs,
ribosomal RNA and any transcript made with modified nucleotides, where the unmodified prediction
is a prediction for a molecule that does not exist.

Reading the result page
------------------------

The first line is the minimum free energy structure in dot-bracket notation, followed by its
free energy in kilocalories per mole. One structure, the best one the energy model found. It is
an answer to the question "which arrangement of pairs is cheapest", not to the question "which
structure does this molecule adopt".

The second line is the ensemble, written in a notation that is not dot-bracket. Brackets and
dots keep their meaning for positions with a strong preference, i.e. more than two thirds, to
pair upstream, to pair downstream or to stay unpaired. The additional symbols are weaker
versions of the same three, and the vertical bar marks a position that is mostly paired but has
partners on both sides. Open and closed brackets need not match. The number that follows, here
−31.43 kcal/mol, is the ensemble free energy, computed from the partition function over all
structures rather than from one of them. It is always lower than the MFE, and the gap between
the two says how much the rest of the ensemble contributes.

The third line is the centroid structure, the structure with the smallest total base pair
distance to every other structure in the ensemble. It is followed by its own energy and by
``d``, its distance from the ensemble. On the sample, the centroid is a different structure from
the MFE, with an energy of −23.70 kcal/mol and a distance of 15.04. A centroid far from the MFE
is a sign of an ensemble with more than one populated arrangement.

The two numbers at the end decide whether the first line should be trusted. The frequency of
the MFE structure in the ensemble is 0.084 here, i.e. about eight percent of the molecules at
equilibrium are predicted to be in the structure the page shows first. Ensemble diversity, 19.35,
is the average base pair distance between structures drawn from the ensemble, and a value of this
size says the ensemble is broad. Those two numbers are the reason the partition function is
worth the extra computation. With isolated pairs forbidden, the same sequence gives a frequency
of 0.176 and a diversity of 16.60, i.e. a better determined fold as well as a more plausible one.

The dot plot is the base pair probability matrix. In the upper triangle a box at row *i* and
column *j* is the probability of the pair between those two positions, drawn with an area
proportional to the probability. The lower triangle shows the MFE structure with boxes of equal
size. Reading the two triangles against each other is the fastest way to see whether the MFE
structure is the only candidate, i.e. whether the upper triangle contains anything the lower one
does not.

The mountain plot draws height against position, where the height at a position is the number
of base pairs that enclose it. Hairpin loops are peaks, other loops are plateaus and helices are
slopes. It is the representation that makes the domain structure of a long molecule visible at a
glance, and the one worth exporting for a figure when the structure drawing becomes a hairball.

The reliability annotation, available only with partition function folding, colours the
structure drawing by how well determined each position is. Positions the ensemble agrees about
and positions it does not are then visible in a single picture, which a plain structure drawing
hides completely. Switching it on costs nothing and is almost always worth it.

The interactive structure plot and the SVG and PostScript downloads are on the same page. Take
what you need within the two days.

When the browser is not enough
-------------------------------

Four situations end the usefulness of the server. A sequence past the limits, where the answer is
a local installation. A batch, i.e. anything that would mean submitting the same form more than
about five times. A confidential sequence, for the reason the help page gives itself. Published work, where the
setting that produced a figure has to be written down, which a form does not do and a command
line does.

There is a fifth case that is not about size. On a long RNA, a transcript or a genome, folding
the whole molecule at once is the wrong model rather than a slow computation, because such a
molecule does not adopt one global structure. The question becomes local, which is what
:link-flat:`RNAplfold <{filename}/blog/2026-11-07-rnaplfold-accessibility.rst>` answers.

The command line version of everything above, i.e. the same options as flags and the same output
as text, is the subject of the
:link-flat:`RNAfold tutorial <{filename}/blog/2026-10-28-rnafold-in-practice.rst>`.

Further reading
---------------

- :link-flat:`RNAfold tutorial: what the output means and when it misleads <{filename}/blog/2026-10-28-rnafold-in-practice.rst>`, the same program on the command line.
- :link-flat:`MFE, centroid or MEA: which RNA structure to believe <{filename}/blog/2026-12-02-mfe-centroid-mea.rst>`, on choosing between the three structures the result page shows.
- :link-flat:`SHAPE and chemical probing tutorial <{filename}/blog/2026-10-19-shape-probing-data-rna-structure-prediction.rst>`, on folding with experimental data.
- `The ViennaRNA web services <https://rna.tbi.univie.ac.at/>`__ at the Institute for Theoretical Chemistry, which host this server and several others.
