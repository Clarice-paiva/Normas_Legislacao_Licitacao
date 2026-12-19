import sys, re, logging
logging.disable(50)
import pypdf
def text(f, pages=None):
    r = pypdf.PdfReader(f)
    t = " ".join((p.extract_text() or "") for p in (r.pages if pages is None else r.pages[:pages]))
    t = re.sub(r"/U([0-9A-F]{4})", lambda m: chr(int(m.group(1), 16)), t)
    return re.sub(r"\s+", " ", t), len(r.pages)
if __name__ == "__main__":
    for f in sys.argv[1:]:
        t, n = text(f, 3); print("==", f, n, "::", t[:700])
