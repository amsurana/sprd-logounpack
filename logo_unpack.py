#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import struct
import gzip

MAGIC_G = ord('G')
MAGIC_Z = ord('Z')

def read_exact(f, n):
    data = f.read(n)
    if len(data) != n:
        raise IOError("Unexpected EOF while reading %d bytes" % n)
    return data

def unpack_logo_bin(logo_bin_path, out_dir):
    with open(logo_bin_path, 'rb') as f:
        # Header: '<BBH' => magic 'G','Z', count (uint16, little-endian)
        g, z, cnt = struct.unpack('<BBH', read_exact(f, 4))
        if g != MAGIC_G or z != MAGIC_Z:
            raise ValueError("Invalid magic, not a supported logo.bin")
        # Skip 5 reserved uint32 values
        _ = read_exact(f, 4 * 5)

        # Read per-chunk sizes (uint32 little-endian)
        sizes = [struct.unpack('<I', read_exact(f, 4))[0] for _ in range(cnt)]

        # Ensure output directory exists
        os.makedirs(out_dir, exist_ok=True)

        extracted_bmps = []
        for idx, sz in enumerate(sizes):
            gz_bytes = read_exact(f, sz)

            # Save the raw gz chunk (optional but useful for inspection)
            gz_path = os.path.join(out_dir, f"img_{idx:03d}.bmp.gz")
            with open(gz_path, 'wb') as gz_out:
                gz_out.write(gz_bytes)

            # Decompress to BMP
            bmp_path = os.path.join(out_dir, f"img_{idx:03d}.bmp")
            with gzip.GzipFile(fileobj=open(gz_path, 'rb')) as gz_in, open(bmp_path, 'wb') as bmp_out:
                bmp_out.write(gz_in.read())
            extracted_bmps.append(bmp_path)

        # Optional: warn if file has trailing bytes
        if f.read(1):
            sys.stderr.write("Warning: trailing bytes detected after expected payloads\n")

    return extracted_bmps

def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <logo.bin> <output_dir>")
        sys.exit(1)
    logo_bin = sys.argv[1]
    out_dir = sys.argv[2]
    bmps = unpack_logo_bin(logo_bin, out_dir)
    print(f"Extracted {len(bmps)} BMP files into: {out_dir}")

if __name__ == "__main__":
    main()
