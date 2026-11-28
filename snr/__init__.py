"""Estimate the signal-to-noise ratio of document chunks with Jev (TypeSafe System One).

Modules, in the order data flows through them:

- `snr.chunks`    split a Markdown file into heading sections and count their tokens.
- `snr.questions` the Jev questions asked about every chunk (the hypothesis under test).
- `snr.jev`       ask Jev (cached), then turn answers into SNR metrics.

See REPORT.md for which questions held up, and README.md for how to run everything.
"""
