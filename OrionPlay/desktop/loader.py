"""Stable bootstrap for the OrionPlay GTK shell. Never run as root."""
import hashlib,os,traceback
from pathlib import Path
import remote_store

HERE=Path(__file__).resolve().parent


def main():
    if os.geteuid()==0:raise RuntimeError("Avvia OrionPlay da un account normale")
    try:
        boot=remote_store.rpc("boot")
        slot=boot["slot"]
        if slot:
            source=(remote_store.location(boot["channel"],slot)/"shell.py").read_bytes()
            if hashlib.sha256(source).hexdigest()!=slot:raise ValueError("Integrità desktop")
            remote_store.active_slot=slot
            context={"__name__":"orion_active","__file__":str(HERE/"shell.py")}
            exec(compile(source,str(HERE/"shell.py"),"exec"),context)
            return context["main"]()
    except Exception:
        traceback.print_exc()
    remote_store.active_slot=None
    from bundled_shell import main as fallback
    return fallback()
