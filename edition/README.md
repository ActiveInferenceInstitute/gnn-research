# Edition 9 release tooling

From the unpacked release root, use Python 3.15 or 3.14 with the restored repositories.

~~~sh
python3.15 -B Program/release.py check
python3.15 -B Program/release.py compare --previous ../Inference-Edition
python3.15 -B Program/release.py build --output ../rebuilt
python3.15 -B Program/release.py verify --output ../rebuilt
~~~

The builder consumes an already rendered and qualified source set, including Git bundles and the manifest. It checks the proof inventory, all committed sources, backend comparisons and paper bindings before making a deterministic ZIP. Timings, journal signatures, platform receipts and rendered PDF metadata are inputs to the build. Replaying a study can be deterministic even when regenerating those inputs changes the release digest. Rebuilding the identical payload reuses a verified archive. Use a new output directory for changed inputs. Never put local depots or credentials under the four release directories.

Use the source manuscript chapters for revision, run scripts/number_equations.py and sh run.sh paper per project, and review new test, print and proof receipts before staging later editions. The older compose.py remains a historical generator.
