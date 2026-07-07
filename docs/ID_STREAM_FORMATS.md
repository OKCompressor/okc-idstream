# OKC ID Stream Formats

ASCII integer streams are the canonical proof/debug format.

Binary and NumPy formats are optimization and integration layers.

## Formats

- ASCII IDs: canonical proof/debug format
- u32 little-endian: stable packed binary format
- u16 little-endian: compact format when max_id <= 65535
- NumPy .npy: Python, ML, and Rengrams input format

## Equality

File SHA256 may differ because ASCII whitespace can normalize.

The canonical equality test is token-sequence equality.

## Rust later

Rust `okc-idpack` should come after the Python semantics freeze.
