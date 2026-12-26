# Python for Artificial Intelligence Quick Reference Handbook

*Illustrated Examples of Semantic Search, Embeddings, RAG, and Answer Verification*

Python Quick Reference Series · Volume 08 · Mohamed Farouk · Code Simplified Press

## The Camera Desk

A North camera handbook says seven days. The current notice says three. Which one should your assistant use? Remove N2 and try again.

Download Code → Download ZIP and extract it. From the folder containing desk.py, use CPython 3.12 (tested on 3.12.16). No external dependencies, model downloads, network services or credentials are needed. Use python3.12 or py -3.12 if appropriate.

~~~sh
python demo.py
python model.py
python -m ch07.ex_07_02
python -m ch07.solve_07_02
python -m unittest -v
~~~

Find your page in [index.csv](index.csv). Run each example as a module, then compare your change with its paired solution. Every chapter has three pairs. The CSV includes multiline transcripts, so use a CSV reader.

| Part | Chapters | Follow the decision |
|---|---|---|
| Evidence | [01](ch01) · [02](ch02) · [03](ch03) · [04](ch04) | Match, question, date, span |
| Retrieval | [05](ch05) · [06](ch06) · [07](ch07) · [08](ch08) | Terms, normalization, embeddings, fusion |
| Answer | [09](ch09) · [10](ch10) · [11](ch11) · [12](ch12) | Budget, generation, verification, abstention |
| Evaluation | [13](ch13) · [14](ch14) · [15](ch15) · [16](ch16) | Recall, error analysis, revisions, review |

## Experiments and limits

- [notices.json](notices.json) holds fictional rules. N4 is a conflict fixture. The default branch is North and date is 15 May 2026. Pass branch=None for a missing field. Try ask(ids=["N1","N3","S1"]) and ask(ids=BASE+["N4"]) after importing ask and BASE from desk.
- [desk.py](desk.py) uses a small controlled vocabulary. One item, a duration intent, a separate branch and a separate date are required. It cannot reliably interpret negation, arbitrary questions, exceptions, mixed topics or branches written inside a query. Validate inputs before extending the example. Malformed records may raise exceptions.
- [model.py](model.py) fits term-by-context counts from short labeled phrases and compares the resulting embeddings with [vectors.json](vectors.json). The six axes are supplied by the author. The desk computes the equivalent counts directly. This model does not learn unseen synonyms. To inspect a revised fit, run python -c "import model; print(model.build())" before changing any stored artifact.
- The generator fits bigram counts to three original patterns and fills slots from a single retrieved passage. It reads the prompt locally. It is a constrained teaching model, not a general LLM. Direct generation skips scope checks. Use ask for the complete path. Recorded output lives in fixtures.py. The verifier only checks two formats against the supplied IDs.
- [demo.py](demo.py) checks eight opening decisions plus eight separate review cases. The ninth opening check (wrong unit) is in test_desk.py. These authored regression checks do not estimate performance on real users. The suite includes 96 subprocess checks.
- [License and attribution](LICENSE.md). Only the companion code and its supporting files are included here.
