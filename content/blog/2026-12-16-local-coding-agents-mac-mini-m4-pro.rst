Local coding agents on a Mac mini M4 Pro: gpt-oss:20b, Qwen3-Coder and Gemma 4 on RNA folding code
###################################################################################################

:date: 2026-12-16
:status: draft
:tags: AI; tools
:category: howto
:section: guides
:bridge: tools
:slug: local-coding-agents-mac-mini-m4-pro
:feedback: guide
:title: Local coding agents on a Mac mini M4 Pro: gpt-oss:20b, Qwen3-Coder and Gemma 4 on RNA folding code
:summary: Local language models as coding agents on a Mac mini with an M4 Pro and 24 GB of memory, served by Ollama and driven by the pi agent, on four RNA bioinformatics tasks graded against exact answers. gpt-oss:20b writes the two easy programs correctly every time, in about a minute. On Zuker and McCaskill folding no model that runs on this machine got beyond half of the checks. Which models qualify, why speed and not memory decides, how the models fail, and how to give an agent the full context length in Ollama.
:description: gpt-oss:20b, Qwen3-Coder 30B, Gemma 4 and others as local coding agents on a 24 GB Mac mini M4 Pro, tested on RNA folding code with exact graders. Includes the fix for Ollama's 8K context default.

.. role:: link-flat(link)
  :class: m-flat m-text

.. container:: series-note

   Local AI coding tools, a short series: :link-flat:`Claude Code with LM Studio <{filename}/blog/2026-04-17-run-claude-code-with-local-llm-macos-qwen3.rst>` · :link-flat:`Claude Code with Ollama <{filename}/blog/2026-09-24-run-claude-code-with-ollama.rst>` · :link-flat:`Codex CLI with a local model <{filename}/blog/2026-09-24-codex-cli-local-model-lm-studio-ollama.rst>` · :link-flat:`Claude Code for data analysis with a local model <{filename}/blog/2026-10-28-claude-code-csv-reproducible-analysis.rst>` · :link-flat:`four agents against ten models <{filename}/blog/2026-11-14-coding-agents-local-models-exo-cluster.rst>` · local agents on a 24 GB Mac mini (this post)

Over the past week I let local language models write scientific code on a Mac mini with
an M4 Pro and 24 GB of unified memory, i.e. complete programs written from a specification
by a coding agent that reads files, runs commands and corrects its own mistakes, with no
person in the loop and no model outside the machine. The test material consists of four
RNA bioinformatics tasks of increasing difficulty, each graded automatically against exact
answers. The outcome is clear in both directions. One model, ``gpt-oss:20b``, writes the
two easy programs correctly every time, in about a minute. On the two hard ones, i.e.
energy-based folding after Zuker and the partition function after McCaskill, no model that
runs on this machine got beyond half of the checks in any attempt, and none averaged even
four of sixteen. The deciding factor is not memory but speed. Below I describe the setup,
including a pitfall with Ollama's context length, and the tasks first, then which models
qualify at all, then the results of the first attempts, the ways in which the models fail,
and finally what this does not settle.

Mac mini M4 Pro, Ollama and the pi coding agent
-----------------------------------------------

The machine is a Mac mini with an M4 Pro and 24 GB of unified memory. The models are
served by Ollama 0.40.18, every one of them with a context of 64K tokens. The agent is pi
1.6.0 in non-interactive mode, with its four built-in tools, namely read, bash, edit and
write. It runs inside macOS ``sandbox-exec``, so that it can write only into its working
directory and reach nothing on the network except the local Ollama, and it starts with a
minimal environment, so that no API key of any provider is visible to it. A single run
consists of a fresh directory, the task specification and one instruction, i.e. to write
the program. When the agent stops, a grader runs sixteen checks against the file it left
behind.

In my `earlier post on the exo cluster <{filename}/blog/2026-11-14-coding-agents-local-models-exo-cluster.rst>`_
I compared four agents on a one-line edit. For this study I tried the same four again, and pi turned out to be the only one that works reliably
with small models. Codex could not obtain usable tool calls from ``gpt-oss:20b``, and pi
has by far the smallest system prompt of the four, which matters when the model has only a
few billion active parameters.

Setting the Ollama context length (num_ctx) for coding agents
-------------------------------------------------------------

Coding agents talk to Ollama through its OpenAI-compatible endpoint
(``http://localhost:11434/v1``), and that endpoint has no parameter for the context
length. Ollama therefore loads the model at the server default, which was 8,192 tokens on
this machine, whatever context the model itself supports and whatever size it was loaded
with before. A coding agent exceeds that with its first request. In a test run, Codex sent
10,142 tokens and the request was refused. Other agents do not always fail as visibly,
since a conversation that no longer fits can also be cut off silently.

The remedy is a derived model with the context length fixed in its definition. It shares
the weights of the original, so it costs no extra disk space, and it leaves the server
default alone for every other model:

.. code-block:: sh

   cat > Modelfile <<'EOF'
   FROM gpt-oss:20b
   PARAMETER num_ctx 65536
   EOF
   ollama create gpt-oss-20b-64k -f Modelfile

The agent is then pointed at ``gpt-oss-20b-64k`` instead of ``gpt-oss:20b``. While the
agent runs, ``ollama ps`` shows the context the model was actually loaded with in its
CONTEXT column. Raising the default for the whole server with the environment variable
``OLLAMA_CONTEXT_LENGTH`` works as well, but then every model is loaded with the large
context and its memory cost, including models that do not need it. All runs below used
derived models of this kind.

Four RNA tasks with exact answers
---------------------------------

Most coding benchmarks test generic programming. I wanted scientific code in which an
almost correct answer is a wrong answer, and in which the correct answer can be checked
exactly. The four tasks are these:

.. list-table::
   :class: m-table
   :header-rows: 1

   * - task
     - what the program must do
     - why it is hard
   * - 1\. Dot-bracket validator
     - Parse RNA secondary structures in dot-bracket notation, including pseudoknot
       brackets, check base pairing, write a table of pairs
     - Many small rules
   * - 2\. Nussinov folding
     - Maximise base pairs with dynamic programming, with a minimum hairpin size and a
       fixed traceback rule
     - Classic DP, plus an exact tie-breaking rule
   * - 3\. Zuker MFE folding
     - Minimum free energy under a simplified nearest neighbour model (stacking, hairpins,
       bulges, interior and multiloops, terminal penalties), plus energy evaluation of a
       given structure
     - Four coupled recursions and many energy rules
   * - 4\. McCaskill partition function
     - The ensemble free energy and base pair probabilities under the same energy model
     - Task 3's recursions in partition function form, plus an outside algorithm

Each task has sixteen checks, and I tested the graders themselves before any model was
scored. For tasks 2 to 4, the answer key agrees with exhaustive enumeration of every
secondary structure on several hundred random sequences, without a single mismatch. For
task 3 this comparison was repeated with multiloop parameters made artificially cheap,
because at realistic parameters a multiloop is never optimal below about 25 nucleotides,
and that part of the recursion would otherwise remain untested. The enumeration itself is
checked against ViennaRNA 2.8.0: with an unbounded energy band, ``RNAsubopt`` lists every
secondary structure of a sequence, regardless of the energy model, and my enumerator
produces exactly the same set of structures, without duplicates, on 300 random sequences
of 15 to 29 nucleotides, half of them rich in G and C so that many base pairs are possible,
i.e. 25,416,437 structures in total. Shorter sequences would test little, since below about
15 nucleotides only trivial structures can form. Faults planted on purpose in the
enumerator, namely dropped GU pairs or a minimum hairpin size of two or four instead of
three unpaired nucleotides, make this comparison fail for every sequence.

In addition, a reference solution scores sixteen of sixteen on every task, a naive
solution scores a fixed lower value (an MFE folder without bulges and interior loops, for
instance, scores ten), and three to five deliberately broken programs per task, each with a
classic mistake such as a stacking table read the wrong way round, an off-by-one index, a
missing terminal penalty or kcal confused with cal, all score below sixteen. A low score
therefore means that the program is wrong, not that the grader is fussy.

Which local models fit and run fast enough in 24 GB
---------------------------------------------------

The first question is whether a model can drive an agent at all. As a first screen I ran
task 1 with the 26 tool-capable models that had accumulated on my machine over the past
months. This is a convenience sample rather than a representative selection of capable
models, so it serves to rule models out, not to rank them. Thirteen of them dropped out at
this stage. The DeepSeek-R1 distillations (7B and 14B), ``granite4:tiny-h`` and
``qwen2.5-coder:14b`` never produced a usable tool call or never wrote the file. Magistral
24B, Mistral Nemo 12B, Mistral Small 3.2 24B, Qwen2.5 14B, Qwen3.5 9B and a Qwen3-30B
community merge called the tools but scored eight of sixteen or less. Gemma 3 (12B and
27B) and Phi-4 have no tool support in Ollama.

The second question is whether a model fits and is fast enough. I loaded each remaining
candidate with a 64K context and timed a prompt of 8,000 tokens, which is the size of a
typical agent turn. The table gives the total number of parameters and, for
mixture-of-experts models, the number active per token, together with the quantisation and
the size on disk:

.. list-table::
   :class: m-table
   :header-rows: 1

   * - model
     - parameters (active)
     - quantisation
     - size
     - on GPU
     - reads prompt (tok/s)
     - writes (tok/s)
     - verdict
   * - ``lfm3``
     - 1.7B
     - NVFP4
     - 1.7 GB
     - 100 %
     - 1830
     - 124
     - fast, weak
   * - ``gemma4:e4b``
     - 8.0B (4B effective)
     - Q4_K_M
     - 9.6 GB
     - 100 %
     - 930
     - 51
     - fast, weak
   * - ``gpt-oss:20b``
     - 20.9B (3.6B)
     - MXFP4
     - 13 GB
     - 100 %
     - 655
     - 50
     - fast and capable
   * - ``gemma-4-26B-A4B``
     - 25.2B (4B)
     - Q4_K_M
     - 18 GB
     - 100 %
     - 554
     - 45
     - fast
   * - ``qwen3-coder:30b``
     - 30.5B (3.3B)
     - Q4_K_M
     - 18 GB
     - 96 %
     - 408
     - 39
     - fast, spills in long runs
   * - ``glm-4.7-flash``
     - 29.9B (3B)
     - Q4_K_M
     - 19 GB
     - 100 %
     - 264
     - 23
     - too slow
   * - ``qwen3:14b``
     - 14.8B
     - Q4_K_M
     - 9.3 GB
     - 100 %
     - 164
     - 20
     - too slow
   * - ``gemma4:12b``
     - 11.9B
     - Q8_0
     - 12 GB
     - 100 %
     - 211
     - 17
     - too slow
   * - ``qwen3.8:27b``
     - 27.8B
     - NVFP4
     - 18 GB
     - 100 %
     - 94
     - 25
     - too slow
   * - ``qwen3.5:27b``
     - 27.8B
     - Q4_K_M
     - 17 GB
     - 100 %
     - 94
     - 12
     - too slow
   * - ``qwen3.6:27b`` (MLX)
     - 27.4B
     - NVFP4
     - 19 GB
     - 100 %
     - 82
     - 13
     - too slow, server errors on long prompts
   * - ``gemma4:31b`` (QAT)
     - 30.7B
     - Q4_0
     - 18 GB
     - 86 % (at 32K)
     - 57
     - 4–7
     - does not fit

A simple rule follows from this table, and the rest of the week confirmed it. On this
machine a model has to fit entirely on the GPU and generate at least about 25 tokens per
second to be usable as a coding agent. Memory is rarely the limit, since all but one of
these models load fully onto the GPU. The exception, the dense 31B Gemma, does not fit
even with a 32K context, and the figures in its row were measured at that size. The limit
is speed, because an agent calls the model dozens of times per task and re-reads its
growing conversation every time. At 90 tokens per second of prompt processing, re-reading a
conversation of 30,000 tokens takes five minutes, at every single step. The 27B dense
models fit in memory, but they drown in their own context. What the number of parameters
per token does is visible in the table. The three fast mixture-of-experts models activate
only 3 to 4 billion parameters per token, whereas the dense models of the same size on
disk compute with all 27 to 31 billion. Being a mixture-of-experts model is not
sufficient, though, as ``glm-4.7-flash`` shows. What remains are five models, three
mixture-of-experts models (``gpt-oss:20b``, ``qwen3-coder:30b`` and ``gemma-4-26B-A4B``)
and two small ones (``lfm3`` and ``gemma4:e4b``), which are fast but, as the next section
shows, too weak.

How gpt-oss:20b, Qwen3-Coder 30B and Gemma 4 score as coding agents
-------------------------------------------------------------------

Each of these five models made independent first attempts at each task, i.e. a fresh
directory, the specification, one instruction and at most 60 minutes. I ran three attempts
per model on tasks 1 and 2 and five on the harder tasks 3 and 4, where the scores scatter
more. The table shows the mean score out of sixteen, the range over the attempts and the
typical time per attempt:

.. list-table::
   :class: m-table
   :header-rows: 1

   * - model
     - 1\. validator
     - 2\. Nussinov
     - 3\. Zuker
     - 4\. McCaskill
   * - ``gpt-oss:20b``
     - 16 (16–16), 1 min
     - 16 (16–16), 1 min
     - 3.2 (0–8), 9 min
     - 2.6 (0–4), 8 min
   * - ``qwen3-coder:30b``
     - 15.0 (13–16), 1 min
     - 7.7 (3–15), 1 min
     - 1.8 (0–3), 20 min
     - 3.4 (1–4), 15 min
   * - ``gemma-4-26B-A4B``
     - 9.3 (0–14), 32 min
     - 10.7 (0–16), 6 min
     - 0 (no file ×5)
     - 0 (no file ×5)
   * - ``lfm3``
     - 7.0 (3–15), 5 min
     - 8.7 (6–13), 6 min
     - 1.8 (0–3), 11 min
     - 2.0 (0–4), 6 min
   * - ``gemma4:e4b``
     - 1.0 (0–2), 1 min
     - 2.3 (1–5), 1 min
     - 0.2 (0–1), 3 min
     - 0.4 (0–2), 2 min

Three things stand out. First, a single model is reliable, and only on the easy tasks.
``gpt-oss:20b`` wrote a correct validator and a correct Nussinov folder in all six
attempts, each in about a minute, while no other model managed both even once. Second, the
other models are close to a lottery. ``qwen3-coder:30b`` scored 3, 5 and 15 on the same
Nussinov task, and ``gemma-4-26B-A4B`` scored 16, nothing and 16, so a single attempt would
have told either story. Third, the hard tasks are out of reach. On Zuker and McCaskill the
best single attempt reached eight of sixteen, and the means lie between zero and 3.4. The
fast models finish within 10 to 20 minutes, well before the limit, with complete and
plausible programs whose energy recursions are wrong, so this is a limit of capability,
not of time. The slow 27B dense models were not part of this round, as they fail the speed
rule. In single attempts before that rule existed, they solved tasks 1 and 2 when given 30
to 60 minutes, and mostly wrote nothing within an hour on tasks 3 and 4.

How local coding agents fail on scientific code
-----------------------------------------------

The failures are as informative as the scores, and since every transcript is recorded in
full, each failure has a cause that can be read off directly:

.. list-table::
   :class: m-table
   :header-rows: 1

   * - failure
     - who
     - what the transcript shows
   * - Out of time
     - 27B dense models on tasks 3–4
     - Still thinking and reading when the 60-minute limit is reached, no file written.
   * - Thinks until the context is full
     - ``gemma-4-26B-A4B`` on tasks 3–4
     - Up to 30 minutes of reasoning without a single tool call. The 64K context fills up,
       the agent compacts the conversation, and the model stops.
   * - Gives up
     - ``gpt-oss:20b``, once in ten attempts on tasks 3–4
     - Nine minutes of reasoning about the McCaskill recursions end in "This is getting too
       complex. Given time, I'm going to stop." The reply is "I'm sorry, but I can't create
       that program for you", with 51 minutes left.
   * - Writes the program into its reply
     - ``gpt-oss:20b``, once in ten attempts on tasks 3–4
     - A complete program in the answer text, then a normal stop. The write tool is never
       called, so there is no file. The weakest models do this every time, the best one
       occasionally.
   * - Fast and wrong
     - ``gpt-oss:20b``, ``qwen3-coder``, ``lfm3`` on tasks 3–4
     - A complete, plausible program within 10 to 20 minutes that fails most checks.
   * - Swaps
     - ``gemma4:31b``, ``qwen3-coder`` at 64K in long runs
     - Above about 20 GB resident, the mini swaps (up to 9.7 GB) and slows down by a factor
       of two to ten.
   * - The server, not the model
     - slow models, before a fix
     - pi abandons a model that sends nothing for five minutes (``Body Timeout Error``). At
       least one result without a file in my first round was caused by this and not by the
       model. The time limit of the turn is now the only cut-off.

Qwen4 and Inkling 2 Mini do not fit in 24 GB
--------------------------------------------

Two models released this month are too large for this machine. The Ollama builds of
Qwen4-35B-A3B are 36 to 37 GB, and its 1-bit community quantisations are too degraded to be
worth testing. Inkling 2 Mini answers every request with a server error in its official
4-bit build, and a 15 GB community build reaches only 23 tokens per second at a 32K
context, below the speed threshold. Both move to the larger machine.

Notes for anyone benchmarking local coding agents
-------------------------------------------------

A few observations concern the method more than the models, and they apply to anyone who
repeats this kind of experiment:

- Each agent should start with a minimal environment. pi alone reads API keys for about
  thirty providers from the environment, and a key that happens to be present decides
  where requests go.
- Time limits measure the machine as much as the model. A result without a file means
  nothing until its transcript has been read.
- The graders have to be tested before the models. Exhaustive enumeration, the comparison
  with ViennaRNA, a reference solution and the planted bugs revealed several mistakes in my
  own graders and specifications before any model saw them.
- A single attempt per model and task is an anecdote. Only ``gpt-oss:20b`` on the easy
  tasks gave the same result every time.
- An agent runs the code it writes, and that code can outlive the agent. One model started
  its own folding program on a sequence of 120 nucleotides with an exponential algorithm.
  The program kept running after the agent had stopped and grew to 198 GB, nearly all of it
  in swap or compressed memory. The six attempts that followed ran on a swapping machine and
  had to be discarded and repeated. The harness now terminates every process left in a
  run's directory after each attempt, and it refuses to start an attempt on a machine that
  is already swapping.

Does a review by a second model help?
-------------------------------------

I also wanted to know whether a review by a second model helps a local model to correct
its code. Because the fast models were mostly either right at the first attempt or far
off, too few attempts in the runs reported above left room for a review to show an effect,
so I ran a separate study on tasks 1 and 2 with the four weaker implementers
(``qwen3-coder:30b``, ``gemma-4-26B-A4B``, ``lfm3`` and ``gemma4:e4b``) and
``gpt-oss:20b``, named in advance, as reviewer. Each first attempt was continued in three
arms, i.e. a second attempt without review, a second attempt after a self-review, and a
second attempt after the review by ``gpt-oss:20b``. In 18 paired runs with room to improve,
the review by the second model did not improve the second attempt on average (mean change
+0.02 of the maximum score compared with no review, 97.5 % CI −0.28 to +0.49, better in 3
runs, equal in 9, worse in 6). Its effect goes in both directions. It lifted ``lfm3`` from 4
to 16 checks in one run and pulled it down from 14 to 5 in another. Self-review changed
equally little. Whether review helps with larger models, and on the hard tasks 3 and 4,
moves to a Mac Studio with an M5 Ultra and 256 GB of memory, with the same tasks, the same
harness and the same evaluation rules. The results will be the subject of an upcoming post.

What I take from this week is that a 24 GB machine is a capable assistant for well-specified
scientific code of moderate difficulty, as long as the model is fast, and that it is not yet
an independent author of the algorithms that RNA folding actually rests on.
