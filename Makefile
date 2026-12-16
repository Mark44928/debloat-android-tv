# debloat-android-tv — Makefile
# Curated markdown list + debloat scripts. The debloat scripts REQUIRE ROOT on
# a real device — NEVER run them here or in CI. The safe gates are the README
# consistency checks, the script syntax check and the --dry-run fixture test.
#
#   make check     README + script consistency, syntax, dry-run fixture
#   make clean     remove nothing (docs and scripts are checked in)

PYTHON ?= python3
# Respect $TMPDIR when set; fall back to Termux path on Android, /tmp on Linux.
TMPDIR ?= $(shell if [ -n "$$TERMUX_VERSION" ]; then echo "/data/data/com.termux/files/usr/tmp"; else echo "/tmp"; fi)
export TMPDIR

.PHONY: check clean

# Every bundled script must stay parseable, not just the three mutators.
SCRIPTS = debloat.sh debloat-safe.sh restore.sh audit.sh report.sh profile.sh \
          backup-packages.sh compare-packages.sh device-info.sh

check:
	$(PYTHON) tests/check_readme.py
	$(PYTHON) tests/check_scripts.py
	bash -n $(SCRIPTS)
	bash tests/check_debloat_dryrun.sh
	bash tests/check_audit.sh

clean:
	@true