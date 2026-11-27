#!/usr/bin/env python3
# Lecteur du format BPAK (Beyond Good & Evil 20th, Switch), relevé le 26/11/2026.
# En-tête 24 octets : "BPAK", u32 version (1), u32 ?, u32 ?, u32 nombre d'entrées, u32 taille de l'index (à la fin du fichier).
# Index : par entrée u8 drapeau, u32 longueur du nom, nom, u32 taille décompressée, u32 taille compressée, u64 0, u64 position (depuis la fin de l'en-tête).
# Données : un bloc LZ4 par entrée (à vérifier sur tous les paks).
import struct, sys
HEAD = 0x18

def index(d):
    magic, ver, a, b, cnt, isz = struct.unpack_from('<4s5I', d, 0)
    assert magic == b'BPAK', magic
    p = len(d) - isz
    out = []
    for _ in range(cnt):
        fl = d[p]; p += 1
        n = struct.unpack_from('<I', d, p)[0]; name = d[p+4:p+4+n].decode('utf-8', 'replace'); p += 4 + n
        u, c, z, o = struct.unpack_from('<IIQQ', d, p); p += 24
        out.append((name, u, c, o, fl))
    return (ver, a, b, cnt, isz), out

def lire(d, e):
    import lz4.block
    name, u, c, o, fl = e
    raw = d[HEAD+o:HEAD+o+c]
    return raw if c == u else lz4.block.decompress(raw, uncompressed_size=u)

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    h, ents = index(d)
    print('entête', h, 'entrées lues', len(ents))
