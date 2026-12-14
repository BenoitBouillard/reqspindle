"""Import through Calc's text filter, then inspect actual cells saved to ODS."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

TABLE="{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
OFFICE="{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
TEXT="{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
OPTIONS="44,34,76,1,1/2/2/2,0,true,false,false,false,false,0,false,false"


def paragraph(node):
    parts=[node.text or ""]
    for child in node:
        if child.tag==TEXT+"s":
            parts.append(" "*int(child.get(TEXT+"c","1")))
        elif child.tag==TEXT+"line-break":
            parts.append("\n")
        elif child.tag==TEXT+"tab":
            parts.append("\t")
        else:
            parts.append(paragraph(child))
        parts.append(child.tail or "")
    return "".join(parts)


def cell_value(node):
    return "\n".join(paragraph(p) for p in node.findall(TEXT+"p"))


def main():
    wire = ["'=1+1","'+12","'-1","'@value","'\t=9","''authored","'\u2003\x01@value",
            'a,"quoted"\nline two',"Ω 𝄞","0012","'\x85"]
    observations=[]
    with tempfile.TemporaryDirectory(prefix="rsp-calc-probe-") as raw:
        directory=Path(raw)
        source=directory/"fixture.csv"
        with source.open("w",encoding="utf-8",newline="") as stream:
            csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator="\n").writerows((value,"sentinel") for value in wire)
        # 44/34 = comma/double quote, 76 = UTF-8, format 2 for both
        # columns = Text, token 13 false = Evaluate formulas off.
        result=subprocess.run([sys.argv[1],"--headless","--nologo","--norestore",
            "-env:UserInstallation="+(directory/"profile").as_uri(),
            "--infilter=Text - txt - csv (StarCalc):"+OPTIONS,"--convert-to","ods",
            "--outdir",str(directory),str(source)],capture_output=True,timeout=30,check=True)
        if not (directory/"fixture.ods").exists():
            raise RuntimeError(result.stderr.decode(errors="replace"))
        with ZipFile(directory/"fixture.ods") as archive:
            root=ET.fromstring(archive.read("content.xml"))
        sheet=root.find(".//"+TABLE+"table")
        rows=[row for row in sheet.findall(TABLE+"table-row")
              if any(c.get(OFFICE+"value-type") for c in row)]
        assert len(rows)==len(wire),len(rows)
        for i,(row,expected) in enumerate(zip(rows,wire,strict=True),start=1):
            cells=[c for c in row.findall(TABLE+"table-cell") if c.get(OFFICE+"value-type")]
            assert len(cells)==2
            value,sentinel=cells
            shown=cell_value(value)
            observations.append(dict(row=i,expected=expected,observed=shown,cell_type=value.get(OFFICE+"value-type"),
                 formula=value.get(TABLE+"formula"),sentinel=cell_value(sentinel),
                 guard_reverses=shown.removeprefix("'")==expected.removeprefix("'")))
        out=directory/"roundtrip"
        out.mkdir()
        # ODS cannot represent every input scalar (such as U+0001) as XML text.
        # Independently export the same Calc imported cells through its CSV filter.
        subprocess.run([sys.argv[1],"--headless","--nologo","--norestore",
            "-env:UserInstallation="+(directory/"profile").as_uri(),
            "--infilter=Text - txt - csv (StarCalc):"+OPTIONS,"--convert-to",
            "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,true,false,false,false,false,0,false,false",
            "--outdir",str(out),str(source)],capture_output=True,timeout=30,check=True)
        with (out/"fixture.csv").open(encoding="utf-8",newline="") as stream:
            recovered=list(csv.reader(stream))
        assert recovered==[[value,"sentinel"] for value in wire]
        for c,(value,_) in zip(observations,recovered,strict=True):
            c["calc_csv_roundtrip"]=value
            c["guard_reverses"]=value.removeprefix("'")==c["expected"].removeprefix("'")
    print(json.dumps(dict(options=OPTIONS,cells=observations),ensure_ascii=True))
    assert all(c["cell_type"]=="string" and c["formula"] is None and c["sentinel"]=="sentinel" for c in observations)
    assert all(c["guard_reverses"] for c in observations)
    assert [c["row"] for c in observations if c["observed"]!=c["expected"]] == [7]

if __name__=="__main__":
    main()
