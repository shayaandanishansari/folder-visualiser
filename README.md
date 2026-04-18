# Folder Structure Visualizer

Generates an interactive HTML visualization of a folder structure. Given a directory path, this tool creates a self-contained HTML file with a React-based collapsible tree view of the folder structure.

---

## Features

- Creates a standalone offline HTML file with interactive folder tree
- Pan, zoom, and scroll the canvas freely
- Collapsible folder structure with intuitive icons
- Dark-themed UI for comfortable viewing
- Cross-platform compatibility
- Zero dependencies (uses Python standard library only)
- No internet required — no external scripts or CDN resources
- Handles permission errors gracefully
- Configurable maximum depth to prevent extremely deep scans

---

## Requirements

- Python 3.8+

---

## Installation

No installation required. Clone the repository and run the `main.py` script directly.

---

## Usage

Basic usage (via main entry point):
```bash
python main.py /path/to/folder
```

Direct usage (via core module):
```bash
python core/generate.py /path/to/folder
```

Custom output filename:
```bash
python main.py /path/to/folder -o my_visualization.html
```

Limit scan depth:
```bash
python main.py /path/to/folder --max-depth 3
```

Output is written to `{folder-name}-structure.html` by default in the input folder's directory.

When specifying an output directory, the tool will use the default filename (`{folder-name}-structure.html`) in that directory.

---

## File Structure

```
folder_visualiser/
├── main.py                 # Entry point (CLI implementation)
├── core/
│   ├── __init__.py
│   └── generate.py         # Core visualization logic
├── README.md               # This file
├── AGENT_INSTRUCTIONS.md   # Agent usage guide
└── LICENSE.md              # License information
```

---

## Agent Usage

See `AGENT_INSTRUCTIONS.md` for commands, error handling, and workflows.

---

## License

MIT License - see [LICENSE.md](LICENSE.md) for full terms.