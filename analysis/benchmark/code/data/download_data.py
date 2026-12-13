"""Verify or assemble the three inputs. Fall back to official URLs when absent."""

from pathlib import Path
import hashlib, json, urllib.request
import os, shutil, tempfile

# Run from any directory as a script, or from the project root / notebooks in Jupyter.
here = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
root = next(
    (x for x in [here, *here.parents] if (x / "data" / "raw").is_dir()), Path.cwd()
)
data_dir = Path(os.environ.get("FALLS_DATA", root / "data" / "raw"))
out = Path(os.environ.get("FALLS_OUT", root / "outputs"))
out.mkdir(exist_ok=True, parents=True)


def digest(path):
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def fetch(f, url, h):
    p = data_dir / f
    if p.exists():
        if digest(p) != h:
            raise ValueError("Source changed. Check codebook and hash for " + str(p))
        return p
    parts = sorted(data_dir.glob(f + ".part*"))
    target = data_dir if os.access(data_dir, os.W_OK) else out / "cache"
    target.mkdir(exist_ok=True, parents=True)
    p = target / f
    if p.exists() and digest(p) == h:
        return p
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp) / f
        if parts:
            with stage.open("wb") as dest:
                for part in parts:
                    with part.open("rb") as src:
                        shutil.copyfileobj(src, dest)
        else:
            urllib.request.urlretrieve(url, stage)
        if digest(stage) != h:
            raise ValueError("Incomplete parts or unexpected upstream version for " + f)
        stage.replace(p)
    return p


if __name__ == "__main__":
    for name, rec in json.loads((root / "data/sources.json").read_text()).items():
        f = fetch(name, rec["url"], rec["sha256"])
        print("Verified", f.name, f.stat().st_size)
