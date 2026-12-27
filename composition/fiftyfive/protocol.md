# Reproducing Campaign LV

[Report](../campaign55.md) · [Scope](../campaign55_plan.md) · [Order tests](order_protocol.md) · [Ulam tests](ulam_plan.md) · [Motion tests](motion_plan.md) · [Return forecasts](returns_forecasts.md) · [Driver](../campaign55.py) · [Measured comparisons](../campaign55_repeat.md) · [Results](../../artifacts/campaign55) · [Verification](../../artifacts/campaign55_verification/checks.json)

## Checking saved evidence

Work at the repository root with assertions enabled. Keep the two [original measurements](../../artifacts/campaign55_replay) and the [regenerated sidecars](../../artifacts/campaign55_verification) separate. Neither check below needs the external topology checkout.

~~~sh
python -B -m composition.fiftyfive._repeat --measured
python -B -m composition.fiftyfive._repeat
python -B -m composition.fiftyfive._observations
python -B -m unittest -q test_composition55_repeat test_composition55_deployment
python -B -m composition.frontier
~~~

[The checker](_repeat.py) reconstructs the complete inventory from the driver. It checks hashes of the sorted name and file-digest lists, the same-run dependency graph, two timing collections and the original physical observations. It requires positive total times, compatible structures and distinct physical measurements. A saved check verifies the common archive against both receipts. Rechecking an exhaustive search requires a fresh run or a separate proof.

All result files are deterministic, including exact scripts, tie choices, host-independent counters and JSON formatting. Each new file must agree with the archive byte for byte. Every call also writes a separate timing file. The driver records elapsed seconds from panel import through return, excluding final printing. Inner fields have the units of their own experiment. [The deployment checks](_deployment.py) reconstruct worker observations and prices for `quotes`, `mailquotes` and `predecessors`. The test suite also rejects a changed worker record and an invalid duration. Recover one comparison with

~~~sh
python -B -m composition.fiftyfive._deployment quotes artifacts/campaign55_replay/quotes.a.json
~~~

The measured decisions can change with host load and order. The comparison studies state which passes they use. Never substitute a later time into a previously registered forecast.

## Environment

Generation used Linux with 16 logical CPUs, CPython 3.14.10 and development headers, GCC 16.2 with C++20, OpenMP, 128-bit integer and x86 popcount support, GMP and its C++ headers, Git, GNU tar, Zstandard and an executable temporary filesystem. Run the viewer tests with Node.js available (26.15.1 here) to include the embedded JavaScript. Both readers open offline in a modern browser. Use the same numerical and solver versions for exact output comparisons.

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
~~~

Retain Git history for the archived corpus and all earlier campaign evidence used by a panel. For a full rerun define the four absolute paths `A15`, `PHYLO_SRC`, `PHYLO_RESULTS` and `LARCH_DATA` as in the [LIV input table](../fiftyfour/protocol.md#fresh-runs). A15 is a second, pinned topology checkout. Only the two quote experiments use it. The measurements of cached trees need the source checkout containing later Git objects. Keep the original data layout and the earlier named inputs, including the native founder data and temporal packs.

## Fresh runs

An individual command, for example `python -B -m composition.campaign55 squares`, takes any same-campaign inputs from the main archive by default. The following loop forces every dependency to come from the same **fresh** run. The two empty directories keep partial results away from the originals. Run this in the environment above.

~~~sh
export PHYLO_SRC PHYLO_RESULTS LARCH_DATA
test "$(git -C "$A15" rev-parse HEAD)" = 360f9a98cb1b62ea9716de5ceb2a6390d524c96a
git -C "$PHYLO_SRC" cat-file -e bb109b56fb7126b9d5843ad908562d48a402e06c
git cat-file -e 8bf4de459a409ae49642ba0c027a1db4914e79e6
order=$("$py" -B -c 'from composition.campaign55 import ORDER
print(*ORDER)')
for run in a b
do
    dir="$out/$run"
    mkdir "$dir"
    for panel in $order
    do
        src="$PHYLO_SRC"
        case "$panel" in
            quotes|mailquotes) src="$A15" ;;
        esac
        echo "$run $panel"
        OGI_PHYLO="$src" "$py" -B -m composition.campaign55 "$panel" \
            --inputs "$dir" --seconds "$dir/$panel.time" > "$dir/$panel.partial"
        mv "$dir/$panel.partial" "$dir/$panel.json"
    done
done
"$py" -B -m composition.fiftyfive._repeat "$out/a" "$out/b"
OGI_PHYLO="$PHYLO_SRC" "$py" -B -m unittest discover -p 'test_composition55*.py' -q
"$py" -B -m unittest -q test_frontier
~~~

One fresh directory is also accepted. Check both versions before replacing any results. For maintainers, `--record` writes two complete comparison receipts after verification. Recorded times sum the panel durations. Runs used overlapping batches and took substantial time. If interrupted, retain completed timing and result files together and rerun incomplete panels and all dependants of any changed inputs. [The 16 experiments from the scope assessment](../lv_pilot/README.md) have a separate driver, archive and tests.
