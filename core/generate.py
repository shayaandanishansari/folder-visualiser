#!/usr/bin/env python3
"""
Folder Structure Visualizer
Generates an interactive HTML visualization of a folder structure.
"""

import argparse
import json
import sys
from pathlib import Path


def build_tree(path, max_depth=None, current_depth=0):
    """
    Recursively builds a tree structure from a given path.
    
    Args:
        path: The path to scan
        max_depth: Maximum depth to scan (None for unlimited)
        current_depth: Current depth in the recursion
    
    Returns:
        A dictionary representing the folder structure
    """
    if max_depth is not None and current_depth >= max_depth:
        return {"name": path.name, "type": "folder", "children": []}

    try:
        # Check if it's a directory
        if not path.is_dir():
            return {"name": path.name, "type": "file"}

        # Get all items in the directory
        items = []
        
        # Separate folders and files for sorting
        folders = []
        files = []
        
        for item in path.iterdir():
            try:
                if item.is_dir():
                    folders.append(item)
                else:
                    files.append(item)
            except (PermissionError, OSError) as e:
                print(f"Warning: Could not access {item}: {e}", file=sys.stderr)
                continue
        
        # Sort folders and files alphabetically
        folders.sort(key=lambda x: x.name.lower())
        files.sort(key=lambda x: x.name.lower())
        
        # Process folders first, then files
        for folder in folders:
            items.append(build_tree(folder, max_depth, current_depth + 1))
        
        for file in files:
            items.append({"name": file.name, "type": "file"})
        
        return {
            "name": path.name,
            "type": "folder",
            "children": items
        }
    
    except PermissionError as e:
        print(f"Warning: Could not access {path}: {e}", file=sys.stderr)
        return {"name": path.name, "type": "folder", "children": []}


def generate_html(tree_data, title):
    """Generate standalone offline HTML: pan/zoom SVG tree, no external dependencies."""
    tree_json = json.dumps(tree_data, ensure_ascii=False)

    template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>__TITLE__</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: #0d1117; overflow: hidden; width: 100vw; height: 100vh; }
    svg { width: 100%; height: 100%; cursor: grab; user-select: none; -webkit-user-select: none; }
    svg.panning { cursor: grabbing; }
  </style>
</head>
<body>
<svg id="c"><g id="vp"></g></svg>
<script>
const DATA = __TREE_DATA__;

const INDENT = 56, NH = 36, VG = 16, PX = 14, ICON_W = 18, FS = 13, CW = 7.6;
const SPINE = 16;
const COL = {
  folderFill: '#21262d', fileFill: '#161b22',
  border: '#30363d', text: '#c9d1d9', icon: '#8b949e', line: '#30363d',
};
const R = 18;

function nw(name) {
  return Math.max(110, PX * 2 + ICON_W + 6 + Math.ceil(name.length * CW));
}

function layout(node, lv, y) {
  node._x = lv * INDENT;
  node._y = y;
  node._w = nw(node.name);
  node._h = NH;
  y += NH + VG;
  if (node.type === 'folder' && node._open !== false && node.children) {
    for (const c of node.children) y = layout(c, lv + 1, y);
  }
  return y;
}

const NS = 'http://www.w3.org/2000/svg';
function mk(tag, attrs) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs ?? {})) e.setAttribute(k, v);
  return e;
}

function folderIcon(x, y) {
  const g = mk('g', {});
  g.append(
    mk('rect', { x, y: y + 2, width: 7,  height: 3,  rx: 1, fill: COL.icon }),
    mk('rect', { x, y: y + 4, width: 15, height: 10, rx: 2, fill: COL.icon })
  );
  return g;
}

function fileIcon(x, y) {
  const g = mk('g', {});
  g.append(
    mk('path', { d: `M${x},${y} h9 l4,4 v10 H${x} z`, fill: COL.icon }),
    mk('path', { d: `M${x+9},${y} v4 h4`, fill: 'none', stroke: '#0d1117', 'stroke-width': '1' })
  );
  return g;
}

let tx = 80, ty = 80, sc = 1;
function applyT() {
  vp.setAttribute('transform', `translate(${tx},${ty}) scale(${sc})`);
}

const svg = document.getElementById('c');
const vp  = document.getElementById('vp');

function render() {
  vp.innerHTML = '';
  const cg = mk('g', {}), ng = mk('g', {});
  vp.append(cg, ng);

  function drawConns(node) {
    if (node.type !== 'folder' || node._open === false || !node.children?.length) return;
    const ch = node.children;
    const sx = ch[0]._x - SPINE;
    cg.append(mk('line', {
      x1: sx, y1: ch[0]._y + NH / 2,
      x2: sx, y2: ch[ch.length - 1]._y + NH / 2,
      stroke: COL.line, 'stroke-width': '1.5', 'stroke-linecap': 'round',
    }));
    for (const c of ch) {
      cg.append(mk('line', {
        x1: sx, y1: c._y + NH / 2, x2: c._x, y2: c._y + NH / 2,
        stroke: COL.line, 'stroke-width': '1.5', 'stroke-linecap': 'round',
      }));
      drawConns(c);
    }
  }

  function drawNode(node) {
    const isF = node.type === 'folder';
    const { _x: x, _y: y, _w: w } = node;

    const rect = mk('rect', {
      x, y, width: w, height: NH, rx: R, ry: R,
      fill: isF ? COL.folderFill : COL.fileFill,
      stroke: COL.border, 'stroke-width': '1',
    });

    const iy = y + NH / 2 - 7;
    const icon = isF ? folderIcon(x + PX, iy) : fileIcon(x + PX, iy);

    const txt = mk('text', {
      x: x + PX + ICON_W + 4, y: y + NH / 2,
      'dominant-baseline': 'middle',
      fill: COL.text,
      'font-family': "'SF Mono','Fira Code','Consolas',monospace",
      'font-size': FS,
      'pointer-events': 'none',
    });
    txt.textContent = node.name;

    ng.append(rect, icon, txt);

    if (isF) {
      rect.style.cursor = 'pointer';
      rect.addEventListener('mousedown', e => e.stopPropagation());
      rect.addEventListener('click', e => {
        e.stopPropagation();
        node._open = !node._open;
        layout(DATA, 0, 0);
        render();
        applyT();
      });
    }

    if (isF && node._open !== false && node.children) {
      for (const c of node.children) drawNode(c);
    }
  }

  drawConns(DATA);
  drawNode(DATA);
}

function initOpen(n) {
  if (n.type === 'folder') { n._open = true; if (n.children) n.children.forEach(initOpen); }
}
initOpen(DATA);

layout(DATA, 0, 0);
render();

requestAnimationFrame(() => {
  try {
    const bb = vp.getBBox();
    if (bb.width > 0) {
      tx = (window.innerWidth  - bb.width)  / 2 - bb.x;
      ty = (window.innerHeight - bb.height) / 2 - bb.y;
      applyT();
    }
  } catch (e) {}
});

// Pan
let pan = false, ox = 0, oy = 0;
svg.addEventListener('mousedown', e => { pan = true; ox = e.clientX; oy = e.clientY; svg.classList.add('panning'); });
window.addEventListener('mousemove', e => {
  if (!pan) return;
  tx += e.clientX - ox; ty += e.clientY - oy;
  ox = e.clientX; oy = e.clientY;
  applyT();
});
window.addEventListener('mouseup', () => { pan = false; svg.classList.remove('panning'); });

// Zoom toward cursor
svg.addEventListener('wheel', e => {
  e.preventDefault();
  const f = e.deltaY < 0 ? 1.1 : 1 / 1.1;
  const r = svg.getBoundingClientRect();
  const px = e.clientX - r.left, py = e.clientY - r.top;
  tx = px + (tx - px) * f;
  ty = py + (ty - py) * f;
  sc *= f;
  applyT();
}, { passive: false });
</script>
</body>
</html>"""

    return template.replace('__TREE_DATA__', tree_json).replace('__TITLE__', title)


def main():
    parser = argparse.ArgumentParser(description="Generate an interactive HTML visualization of a folder structure")
    parser.add_argument("path", help="Path to the folder to visualize")
    parser.add_argument("-o", "--output", help="Output HTML file path (default: {folder-name}-structure.html in the input folder)")
    parser.add_argument("--max-depth", type=int, help="Maximum depth to scan (default: unlimited)")
    
    args = parser.parse_args()
    
    # Validate the path
    target_path = Path(args.path).resolve()
    if not target_path.exists():
        print(f"Error: Path does not exist: {target_path}", file=sys.stderr)
        sys.exit(1)
    
    if not target_path.is_dir():
        print(f"Error: Path is not a directory: {target_path}", file=sys.stderr)
        sys.exit(1)
    
    # Build the tree structure
    tree = build_tree(target_path, args.max_depth)
    
    # Generate output filename
    if args.output:
        output_path = Path(args.output)
        # If the output path is a directory, use the default filename in that directory
        if output_path.is_dir():
            output_path = output_path / f"{target_path.name}-structure.html"
    else:
        # Default output location is in the same directory as the input
        output_path = target_path.parent / f"{target_path.name}-structure.html"
    
    # Generate HTML
    html_content = generate_html(tree, f"{target_path.name} Structure")
    
    # Write to file
    try:
        output_path.write_text(html_content, encoding="utf-8")
        print(json.dumps({"output_path": str(output_path.resolve())}))
    except Exception as e:
        print(f"Error writing to file: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()