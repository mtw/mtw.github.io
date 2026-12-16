Caveats to deep learning approaches to RNA secondary structure prediction
#########################################################################

:date: 2021-12-16
:modified: 2026-12-17
:tags: ViennaRNA; AI
:category: publications
:doi: 10.3389/fbinf.2022.835422
:paper_title: Caveats to deep learning approaches to RNA secondary structure prediction
:journal: Front. Bioinform.
:year: 2022
:paper_license: CC BY 4.0
:paper_authors: Christoph Flamm, Julia Wielach, Michael T. Wolfinger, Stefan Badelt, Ronny Lorenz, Ivo L. Hofacker
:slug: Caveats-to-deep-learning-approaches-to-RNA-secondary-structure-prediction
:title: Deep learning for RNA secondary structure prediction: the caveats
:description: Neural networks trained on biased RNA data learn the dataset, not folding. What the 2022 paper tested with synthetic data, and what it means for AI in RNA.
:summary: This paper shows that many deep learning models for RNA secondary structure prediction learn dataset bias more readily than RNA folding rules, and explains what that means for the future of AI in RNA biology.

.. container:: m-col-t-10 m-center-t m-col-s-10 m-center-s m-col-m-6 m-right-m

   .. figure:: {static}/files/papers/preview/Preview__Flamm-2022.001small.webp
          :alt: Input/output encoding for predicting RNA paired/unpaired status using a BLSTM
          :figclass: m-figure m-flat

.. role:: link-flat-strong(link)
  :class: m-flat m-text m-strong

.. role:: link-flat(link)
  :class: m-flat m-text

.. role:: ul
  :class: m-text m-ul

.. role:: doi(link)
  :class: doi

.. container:: series-note

   Looking for the ViennaRNA citation? The package reference is
   :link-flat:`ViennaRNA Package 2.0 <https://doi.org/10.1186/1748-7188-6-26>` (Lorenz,
   Bernhart, Höner zu Siederdissen, Tafer, Flamm, Stadler and Hofacker, *Algorithms Mol.
   Biol.* 6:26, 2011). Which paper to cite for which program, and the RNAfold, SHAPE and
   RNAplfold tutorials, are on
   :link-flat:`RNA secondary structure prediction <{filename}/rna-structure-prediction.rst>`.

**In short:** deep learning predictors of RNA secondary structure can score well on standard benchmarks while learning little about folding. Trained on biased data they fail on structures outside the training distribution, and even on unbiased synthetic data several architectures do not recover basic structural constraints. Evaluate on family-level splits, and prefer methods that keep physical or comparative priors.

A longer explanation of the evaluation problem, of what the synthetic data test showed and of what has changed in the field since is given in :link-flat:`AI for RNA structure prediction: what deep learning models learn <{filename}/blog/2026-10-28-deep-learning-rna-secondary-structure-prediction.rst>`.

Deep learning for RNA secondary structure prediction has an obvious appeal. If neural networks can infer structure directly from sequence, perhaps they can move past some of the limitations of classical thermodynamic folding. That promise has made the area popular, but it has also brought in a familiar problem from other parts of machine learning. Strong benchmark numbers can hide the fact that a model has learned properties of the dataset rather than properties of the underlying biology.

That is the central concern of this paper. Instead of asking only whether a model performs well on a standard test split, we ask what it has actually learned. Has it captured transferable principles of RNA folding, or has it mostly memorized the structural biases of the RNAs it saw during training? For RNA structure prediction the difference decides what a model is worth. The real task is to say something useful about RNAs with new sequence-structure relationships.

The methodological approach is deliberately controlled: we use inverse RNA folding to generate synthetic datasets with known structural properties, which lets us vary the amount of bias in the training data instead of merely inheriting whatever bias happened to be present in a benchmark collection. That setup makes it possible to compare model behavior on "more of the same" against genuinely novel structural patterns. The paper sets up a stress test for generalization.

The result is sobering but informative, because when neural networks are trained on biased datasets, they can perform surprisingly well on held-out sequences that fold into familiar classes of structures. Once the test set contains structures outside those familiar patterns, performance drops sharply. The models generalize across sequence variation far more readily than they generalize across structural novelty. That is a warning sign for anyone hoping to use deep learning as a drop-in replacement for biophysical RNA folding models.

Removing the dataset bias does not solve the problem either. Even on unbiased synthetic data, several architectures struggle to recover basic structural constraints reliably. Some models predict pairing patterns whose scaling with sequence length is inconsistent with valid secondary structures. Others produce artifacts that resemble pseudoknots or base triples even when the ViennaRNA-style ground truth does not contain such features at all. These errors mark a mismatch between model output and the combinatorial rules that define the object being predicted.

I still find the article important years later because it is not an
anti-AI paper but a paper about technical honesty. If machine
learning is going to contribute meaningfully to RNA biology, evaluation
has to distinguish memorization from mechanism. The models also have to
respect the structural constraints of RNA, which is more than fitting
correlations in a benchmark. The work argues, implicitly, for
approaches that combine learning with stronger priors, explicit
structure constraints, or experimental information instead of assuming
that larger networks alone will fix the problem.

The related practical question is when a structure predictor explains a
mechanism well enough to influence an experimental decision. The answer depends less on whether a model is branded as AI and more
on whether the evidence is robust, interpretable, and proportionate to
the cost of the next step.

Readers who arrive here from an AI angle may also want to look at some of my other work from the opposite direction. In :link-flat:`Predicting RNA structures from sequence and probing data <{filename}/blog/2016-07-01-Predicting_RNA_Structures_from_Sequence_and_Probing_Data.rst>`, I discuss how experimental structure probing can be integrated with computational prediction. In :link-flat:`Conserved RNA regulatory switches in living cells <{filename}/blog/2025-06-17-Conserved-RNA-Regulatory-Switches-in-Living-Cells.rst>`, the focus shifts to transcriptome-scale structural ensembles and experimentally anchored regulatory switches. If you are more interested in dynamic folding than static structure, :link-flat:`co-transcriptional RNA-ligand interaction dynamics <{filename}/blog/2018-07-01-Efficient_Computation_of_Cotranscriptional_RNA-Ligand_Interaction_Dynamics.rst>` shows the kind of mechanistic modeling that remains hard to replace with black-box prediction alone.

The thermodynamic model this paper measures against, the ensemble it computes and how to
read a prediction from it are what we teach in `ViennaRNA training from the developers
<https://rnaforecast.com/training/?utm_source=michaelwolfinger.com&utm_medium=referral&utm_campaign=viennarna-training&utm_content=caveats>`__.

.. frame:: Abstract


   Machine learning (ML) and in particular deep learning techniques have gained popularity for predicting structures from biopolymer sequences. An interesting case is the prediction of RNA secondary structures, where well established biophysics based methods exist. These methods even yield exact solutions under certain simplifying assumptions. Nevertheless, the accuracy of these classical methods is limited and has seen little improvement over the last decade. This makes it an attractive target for machine learning and consequently several deep learning models have been proposed in recent years. In this contribution we discuss limitations of current approaches, in particular due to biases in the training data. Furthermore, we propose to study capabilities and limitations of ML models by first applying them on synthetic data that can not only be generated in arbitrary amounts, but are also guaranteed to be free of biases. We apply this idea by testing several ML models of varying complexity. Finally, we show that the best models are capable of capturing many, but not all, properties of RNA secondary structures. Most severely, the number of predicted base pairs scales quadratically with sequence length, even though a secondary structure can only accommodate a linear number of pairs.

Figures and Data
================

.. image-grid::

  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.001.png

  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.002.png
  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.003.png

  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.004.png
  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.005.png

  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.006.png
  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.007.png

  {static}/files/QuickSlide/QuickSlide__Flamm-2022/QuickSlide__Flamm-2022.008.png

Citation
========

  | :link-flat-strong:`Caveats to deep learning approaches to RNA secondary structure prediction <https://doi.org/10.3389/fbinf.2022.835422>`
  | Christoph Flamm, Julia Wielach, :ul:`Michael T. Wolfinger`, Stefan Badelt, Ronny Lorenz, Ivo L. Hofacker
  | *Front. Bioinform.* 2:835422 (2022) | :doi:`doi:10.3389/fbinf.2022.835422 <https://doi.org/10.3389/fbinf.2022.835422>` | :link-flat:`PDF <{static}/files/papers/Flamm-2022.pdf>` | :link-flat:`Figures <{static}/files/QuickSlide/QuickSlide__Flamm-2022.pdf>`


