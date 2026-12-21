"""Pack an already compiled PPC64 binary and optional data directory."""
import argparse, sys, zipfile, io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"desktop"))
import protocol as p


def pack(program, assets=None):
    data=io.BytesIO()
    paths=[("game",program)]
    if assets:
        p.require(assets.is_dir() and not assets.is_symlink(),"Cartella data mancante")
        for f in sorted(assets.rglob("*")):
            p.require(not f.is_symlink(),"Niente collegamenti")
            if f.is_file():paths.append(("data/"+f.relative_to(assets).as_posix(),f))
    with zipfile.ZipFile(data,"w") as archive:
        for name,f in paths:
            archive.writestr(zipfile.ZipInfo(name),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    payload=data.getvalue()
    p.require(len(payload)<=p.LIMIT-28,"Superato il limite")
    for _ in p.files(payload):pass
    return payload


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("game",type=Path)
    a.add_argument("output",type=Path)
    a.add_argument("--data",type=Path)
    args=a.parse_args()
    payload=pack(args.game,args.data)
    args.output.write_bytes(payload)
    print(p.sha(payload),args.output)
