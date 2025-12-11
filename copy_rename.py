from pathlib import Path
import shutil

CHUNK_SIZE = 2500  # max lines per combined file

def flatten_name(py_file: Path, source_root: Path) -> str:
    """
    Convert a file path into a flattened dotted name.
    Example: source/gui/controllers/project_controller.py →
             source.gui.controllers.project_controller.py.txt
    """
    rel = py_file.relative_to(source_root)
    parts = rel.with_suffix("").parts
    return ".".join(parts) + ".py.txt"

def scan_structure(source_root: Path):
    """Return list of (path, line_count)."""
    files = []
    for py_file in source_root.rglob("*.py"):
        if "__pycache__" in py_file.parts or py_file.name.startswith("."):
            continue
        try:
            line_count = sum(1 for _ in py_file.open("r", encoding="utf-8"))
        except Exception:
            line_count = 0
        files.append((py_file, line_count))
    return sorted(files, key=lambda x: str(x[0]))

def write_index(files, out_path: Path):
    with out_path.open("w", encoding="utf-8") as idx:
        idx.write("# Project Code Structure Index\n\n")
        for f, n in files:
            idx.write(f"{f} — {n} lines\n")

def copy_and_flatten(files, source_root: Path, py_txt_root: Path):
    """Copy each file into py_txt with flattened dotted naming."""
    for f, _ in files:
        flat_name = flatten_name(f, source_root)
        dest = py_txt_root / flat_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        text = f.read_text(encoding="utf-8", errors="ignore")
        dest.write_text(text, encoding="utf-8")

def build_combined(files, out_prefix: Path):
    """Concatenate files into parts up to CHUNK_SIZE lines."""
    part = 1
    current_lines = 0
    buffer = []
    audit = []

    for f, n in files:
        text = f.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines(True)
        if current_lines + len(lines) > CHUNK_SIZE and buffer:
            # flush current buffer
            out_file = out_prefix.with_name(f"{out_prefix.stem}_part{part}.txt")
            out_file.write_text("".join(buffer), encoding="utf-8")
            audit.append((part, current_lines))
            buffer.clear()
            current_lines = 0
            part += 1
        # add file header + content
        buffer.append("#" * 80 + "\n")
        buffer.append(f"# {f}\n")
        buffer.append("#" * 80 + "\n\n")
        buffer.extend(lines)
        buffer.append("\n\n")
        current_lines += len(lines)
    # flush remainder
    if buffer:
        out_file = out_prefix.with_name(f"{out_prefix.stem}_part{part}.txt")
        out_file.write_text("".join(buffer), encoding="utf-8")
        audit.append((part, current_lines))
    return audit

def main():
    project_root = Path.cwd()
    source_root = project_root / "."
    py_txt_root = project_root / "py_txt"
    py_txt_root.mkdir(exist_ok=True)

    files = scan_structure(source_root)
    write_index(files, py_txt_root / "combined_index.txt")

    # Copy each file individually with flattened naming
    copy_and_flatten(files, source_root, py_txt_root)

    # Build combined chunked parts
    audit = build_combined(files, py_txt_root / "__combined_source.txt")

    print("[audit] Combined parts created:")
    for part, lines in audit:
        print(f"  part{part}: {lines} lines")

if __name__ == "__main__":
    main()
