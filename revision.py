"""Reproduce 2.001 without reserializing unrelated OpenType data."""
import hashlib
import struct
from io import BytesIO

import uharfbuzz as hb
from fontTools.ttLib import TTFont

# Each tuple contains the approved 2.000 input and 2.001 output SHA-256.
REVISIONS = {
    False: (
        "634b28b4fd185f94984662de420589fc92d68cb1748145664ea8fbf5a42ee9f0",
        "ca871607c23e66f48c416cf13d8b9b37382589f99f7b65e9e445e806953e6daa",
    ),
    True: (
        "21906cfda043cd600a573675610519d6a5f39541bfd505241e84f3098a43a506",
        "8becb07783a28e06c259a81ec12e890752e5dbf7e23097fccc5aea8d0c185913",
    ),
}


def width(font, word):
    buf = hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return sum(p.x_advance for p in buf.glyph_positions)


def verify(original, result, italic):
    with TTFont(BytesIO(result)) as font:
        assert font["name"].getDebugName(5) == "Version 2.001"
        assert len(font.getGlyphOrder()) == 1242
        assert len(font["fvar"].instances) == 9
        if italic:
            table = font["GPOS"].table.LookupList.Lookup[5].SubTable[0]
            cmap = font.getBestCmap()
            assert table.Coverage.glyphs[22] == cmap[ord("f")]
            pair = table.PairSet[22].PairValueRecord[7]
            assert pair.SecondGlyph == cmap[ord("o")]
            assert pair.Value1.XAdvance == -205

    old, new = (hb.Font(hb.Face(data)) for data in (original, result))
    for weight in range(100, 901, 100):
        for face in (old, new):
            face.set_variations({"wght": weight})
        for word in ("fo", "before", "formal", "first", "offered", "coffee", "after"):
            expected = 205 * word.count("fo") if italic else 0
            assert width(old, word) - width(new, word) == expected, (word, weight)


def digest(data):return hashlib.sha256(data).hexdigest()


def checksum(data):
    padded=bytes(data)+bytes((-len(data))%4)
    return sum(struct.unpack('>%dI'%(len(padded)//4),padded)) & 0xffffffff


def revise(data,italic):
    # Only valid on the exact 2.000 release files specified below.
    baseline, target = REVISIONS[italic]
    if digest(data) != baseline:
        raise ValueError("Expected the approved 2.000 font")
    b=bytearray(data)
    records={}
    for i in range(struct.unpack_from('>H',b,4)[0]):
        pos=12+16*i
        tag,cs,off,size=struct.unpack_from('>4sIII',b,pos)
        records[tag]=(pos,off,size)
    head=records[b'head'][1]
    struct.pack_into('>I',b,head+8,0)
    struct.pack_into('>I',b,head+4,round(2.001*65536))
    name,size=records[b'name'][1:]
    names=bytes(b[name:name+size])
    old='2.000'.encode('utf-16-be')
    if names.count(old)!=2:raise ValueError("Unexpected version records")
    b[name:name+size]=names.replace(old,'2.001'.encode('utf-16-be'))
    if italic:
        # Lookup 5, pair position subtable 0, Coverage index 22 (f),
        # pair record 7 (o). Keep the variation device and all outlines.
        gp=records[b'GPOS'][1]
        def u(pos):return struct.unpack_from('>H',b,gp+pos)[0]
        ll=u(8);lk=ll+u(ll+12);st=lk+u(lk+6)
        ps=st+u(st+10+2*22);pair=ps+2+6*7
        if (u(lk),u(st),u(st+4),u(st+6),pair,u(pair),u(pair+2))!=(2,1,68,0,1676,80,0):
            raise ValueError("Unexpected pair positioning data")
        struct.pack_into('>h',b,gp+pair+2,-205)
    for tag in [b'head',b'name',b'GPOS']:
        pos,off,size=records[tag]
        struct.pack_into('>I',b,pos+4,checksum(b[off:off+size]))
    struct.pack_into('>I',b,head+8,(0xb1b0afba-checksum(b))&0xffffffff)
    if checksum(b)!=0xb1b0afba:raise ValueError("Invalid font checksum")
    result = bytes(b)
    if digest(result) != target:
        raise ValueError("Unexpected 2.001 font")
    verify(data, result, italic)
    return result
