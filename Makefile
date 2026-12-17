.PHONY: help verify-checksums test clean

help:
	@echo "Available targets:"
	@echo "  make verify-checksums  Verify SHA256SUMS for all tracked artifacts"
	@echo "  make test              Run offline unit tests"
	@echo "  make clean             Remove temporary Python cache files"

verify-checksums:
	shasum -a 256 -c SHA256SUMS

test:
	PYTHONPATH=src pytest -q src/osworld/tests/test_arms.py src/osworld/tests/test_gates.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
