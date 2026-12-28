# Reproducing Campaign LVI

[Report](../campaign56.md) · [Scope](../campaign56_plan.md) · [Driver](../campaign56.py) · [Checker](_repeat.py) · [Panel results](../../artifacts/campaign56) · [Coverage and comparison receipt](../../artifacts/campaign56_verification/checks.json)

## Saved evidence

Run at repository root with Python assertions enabled. These commands read the archived results and their timing records. No separate topology checkout is needed for these checks.

~~~sh
python -B -m composition.fiftysix._repeat
python -B -m composition.fiftysix._repeat --measured
python -B -m unittest -q test_composition56_repeat test_composition56_menuclock test_composition56_sidebanks
python -B -m composition.frontier
~~~

[A](../../artifacts/campaign56_verification/a.json) and [B](../../artifacts/campaign56_verification/b.json) are the original evidence collections assembled across the campaign. Each entry is one completed panel's timing record. A covers all archived panels. The receipt's `single` list names every panel for which only A is certified. Interruptions and thermal limits affected the coverage of B. A missing repeat supplies no second observation. The `bytewise` count gives the number checked in **both** collections. A and B have their own counts and file digests. The driver discovers panel names and orders them by the literal `REQUIRES` declarations.

At recording, the checker compares each available output with the common archive byte for byte. It retains a digest of sorted name and file-digest pairs for each inventory, plus a digest of each canonical timing dictionary. A saved check rebuilds the two inventories using those common result files and validates the timing records and physical decisions again. It checks consistency of evidence. A solver proof or another execution is still needed to independently confirm an exhaustive calculation. The checker cannot establish the provenance of a copied file.

The driver's `total` is elapsed seconds from panel import through return. It excludes result printing. An interruption can inflate elapsed time. The recorded sums include overlapping jobs and cannot be interpreted as campaign wall time. Other fields use the units of the corresponding study. Repeated timing records must agree in structure and differ in value. All readings must be finite and nonnegative with positive total. The [clock checks](_receipts.py) also validate physical details and reconstruct the deployment prices. Host load, build order and service times can change the ranking. The deterministic files retain the experimental choices and work counters.

Recover the [display prefix comparison](../campaign56_menuclock.md) and [packed graph timings](../campaign56_sidebanks.md) directly from a checked collection. Change the final argument of either extraction to `b` only if a second observation is recorded for that panel.

~~~sh
tmp=$(mktemp -d)
python -B -m composition.fiftysix._repeat --extract menuclock a > "$tmp/menuclock.time"
python -B -m composition.fiftysix._menuprofiles "$tmp/menuclock.time"
python -B -m composition.fiftysix._repeat --extract tripleclock a > "$tmp/tripleclock.time"
python -B -m composition.fiftysix._receipts tripleclock "$tmp/tripleclock.time"
~~~

The two instrumented panels contain multiple internal trials. Those trials and the derived decisions belong to the same observation as their timing file. The physical digests omit the driver's outer elapsed time so that substituting a new total for an old trial cannot count as a repeat.

## Environment for regeneration

The generation host used Linux, CPython 3.14.10 with development headers, GCC 16.2 with C++20, OpenMP, 128-bit integer and x86 popcount support, GMP and its C++ headers, Git, GNU tar, Zstandard and an executable temporary filesystem. Keep earlier archives and the historical Git objects used by the studies. Supply the four absolute paths `A15`, `PHYLO_SRC`, `PHYLO_RESULTS` and `LARCH_DATA` as in the [LIV input table](../fiftyfour/protocol.md#fresh-runs). Only `menuclock` switches to the pinned A15 checkout. Preserve the native temporal and founder packs. The [previous protocol](../fiftyfive/protocol.md) gives the preceding generation environment.

~~~sh
set -eu
out=$(mktemp -d)
echo "$out"
python3.14 -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install Cython==3.3.2 gmpy2==2.3.2 highspy==1.16.1 \
    mpmath==1.3.0 networkx==3.6.1 numpy==2.5.5 python-sat==1.9.dev27 \
    scipy==1.18.1 sympy==1.14.0 z3-solver==5.5.0.0 pytest==9.2.0
export PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PHYLO_SRC PHYLO_RESULTS LARCH_DATA
test "$(git -C "$A15" rev-parse HEAD)" = 360f9a98cb1b62ea9716de5ceb2a6390d524c96a
git -C "$PHYLO_SRC" cat-file -e bb109b56fb7126b9d5843ad908562d48a402e06c
git cat-file -e 8bf4de459a409ae49642ba0c027a1db4914e79e6
~~~

## Fresh comparisons

Individual panels use archived prerequisites by default. For example, `python -B -m composition.campaign56 frontbounds` checks the frontier count from earlier outputs. The serial loop below regenerates every declared prerequisite in the same directory as its consumer. Full generation can take many hours. Use separate directories for the two executions and keep each timing file with its own result.

~~~sh
order=$("$py" -B -c 'from composition.campaign56 import ORDER
print(*ORDER)')
for run in a b
do
    dir="$out/$run"
    mkdir "$dir"
    for panel in $order
    do
        src="$PHYLO_SRC"
        if [ "$panel" = menuclock ]
        then
            src="$A15"
        fi
        echo "$run $panel"
        OGI_PHYLO="$src" "$py" -B -m composition.campaign56 "$panel" \
            --inputs "$dir" --seconds "$dir/$panel.time" > "$dir/$panel.partial"
        mv "$dir/$panel.partial" "$dir/$panel.json"
    done
done
"$py" -B -m composition.fiftysix._repeat "$out/a" "$out/b"
OGI_PHYLO="$PHYLO_SRC" "$py" -B -m unittest discover -p 'test_composition56*.py' -q
"$py" -B -m unittest -q test_frontier
~~~

A fresh comparison requires both complete directories, even for panels listed as single in the original receipt. It rejects missing and extraneous result or timing files, different deterministic bytes, identical timing records, and reuse of a saved physical observation. To resume, rerun incomplete panels and every consumer whose inputs changed. A partial result cannot substitute for a completed run.

For maintainers only, `--record DIR_A DIR_B` replaces the three saved files after validating the designated original collections. To document an interruption at recording time, append `--single` followed by the affected panel names. Each such panel must be present in A and absent from B, including its timing file. Keep every other panel in both. Record the reasons and the consequences for any dependent studies in the report. Review the measurement claims before replacing the evidence.
