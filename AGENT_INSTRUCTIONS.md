# Agent Instructions — Folder Structure Visualizer

## Overview

Generates an interactive HTML visualization of a folder structure. The `main.py` script creates a standalone HTML file with a React-based collapsible tree view of the provided directory structure.

All scripts output JSON to stdout for agent-friendly processing.

## Prerequisites

- Python 3.8+

---

## Scripts

### `main.py` — Main entry point (CLI implementation)
### `core/generate.py` — Core visualization logic

```bash
python main.py /path/to/folder
```

```json
{"output_path": "/absolute/path/to/output/folder-structure.html"}
```

**Input resolution:** accepts absolute or relative paths to directories.

```bash
# Various ways to specify the input directory
python main.py ./my_project
python main.py /home/user/my_project
python main.py ../relative/path/to/folder
```

**Output filename** can be customized with `-o` or `--output`. By default, the output file will be saved in the same directory as the input folder with the name `{folder-name}-structure.html`.

```bash
python main.py /path/to/folder -o my_visualization.html
```

Or specify an output directory (the default filename will be used in that directory):

```bash
python main.py /path/to/folder -o /path/to/output/directory
```

Or specify a full path:

```bash
python main.py /path/to/folder -o /path/to/output/directory/custom-name.html
```

**Max depth** can be limited with `--max-depth` to prevent scanning deeply nested structures:

```bash
python main.py /path/to/folder --max-depth 3
```

Default behavior is to scan the entire directory structure without depth limits.

---

## Workflow

```bash
# 1. Run the generator on a directory
python main.py /path/to/folder
# 2. Open the generated HTML file in a browser
# 3. Interact with the collapsible folder structure
```

---

## Error Handling

All errors return `{"error": "<message>"}` and exit with code 1. Common causes:
- Input path does not exist
- Input path is not a directory
- Insufficient permissions to read the directory or its contents
- Issues writing the output file