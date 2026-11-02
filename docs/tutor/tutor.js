/* A-Maze-ing Tutor
 *
 * The classes below mirror the Python package mazegen (same names, same
 * methods) so the traced steps match the source shown on the left.
 * Each algorithm is a JavaScript generator function (function*): it runs the
 * real algorithm and "yields" a snapshot every time an interesting Python
 * line executes. The player then lets you walk through the snapshots.
 */
"use strict";

/* ----------------------------------------------------------------------- */
/* Deterministic random numbers (Python has random.Random(seed); JS has no  */
/* seedable generator, so we use the small "mulberry32" formula).          */
/* ----------------------------------------------------------------------- */
class Random {
  constructor(seed) { this.state = (seed >>> 0) || 0x9e3779b9; }
  next() {
    let t = (this.state += 0x6D2B79F5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  choice(list) { return list[Math.floor(this.next() * list.length)]; }
  shuffle(list) {
    for (let i = list.length - 1; i > 0; i--) {
      const j = Math.floor(this.next() * (i + 1));
      [list[i], list[j]] = [list[j], list[i]];
    }
  }
}

/* ----------------------------------------------------------------------- */
/* mazegen/cell.py                                                          */
/* ----------------------------------------------------------------------- */
const WALL_BITS = { N: 1, E: 2, S: 4, W: 8 };
const DIRECTIONS = { N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0] };
const OPPOSITE = { N: "S", E: "W", S: "N", W: "E" };
const PATTERN_42 = ["#.#.###", "#.#...#", "###.###", "..#.#..", "..#.###"];

class Cell {
  constructor(x, y) {
    this.x = x; this.y = y;
    this.walls = { N: true, E: true, S: true, W: true };
    this.visited = false; this.is_pattern = false;
  }
  has_wall(d) { return this.walls[d]; }
  open_wall(d) { this.walls[d] = false; }
  close_wall(d) { this.walls[d] = true; }
  open_directions() { return Object.keys(this.walls).filter(d => !this.walls[d]); }
  is_dead_end() { return this.open_directions().length === 1; }
  to_hex() {
    let value = 0;
    for (const [d, bit] of Object.entries(WALL_BITS)) if (this.walls[d]) value = value | bit;
    return value.toString(16);
  }
  toString() { return `Cell(${this.x}, ${this.y})`; }
}

/* ----------------------------------------------------------------------- */
/* mazegen/maze.py                                                          */
/* ----------------------------------------------------------------------- */
class Maze {
  constructor(width, height) {
    this.width = width; this.height = height; this.grid = []; this.pattern_cells = [];
    for (let y = 0; y < height; y++) {
      const row = [];
      for (let x = 0; x < width; x++) row.push(new Cell(x, y));
      this.grid.push(row);
    }
  }
  in_bounds(x, y) { return x >= 0 && x < this.width && y >= 0 && y < this.height; }
  get_cell(x, y) { return this.grid[y][x]; }
  all_cells() { return this.grid.flat(); }
  neighbour(cell, d) {
    const [dx, dy] = DIRECTIONS[d];
    return this.in_bounds(cell.x + dx, cell.y + dy) ? this.get_cell(cell.x + dx, cell.y + dy) : null;
  }
  open_passage(cell, d) { const o = this.neighbour(cell, d); if (o) { cell.open_wall(d); o.open_wall(OPPOSITE[d]); } }
  close_passage(cell, d) { const o = this.neighbour(cell, d); if (o) { cell.close_wall(d); o.close_wall(OPPOSITE[d]); } }
  unvisited_neighbours(cell) {
    const r = [];
    for (const d of Object.keys(DIRECTIONS)) { const o = this.neighbour(cell, d); if (o && !o.visited) r.push([d, o]); }
    return r;
  }
  open_neighbours(cell) {
    const r = [];
    for (const d of Object.keys(DIRECTIONS)) { const o = this.neighbour(cell, d); if (o && !cell.has_wall(d)) r.push([d, o]); }
    return r;
  }
  can_hold_pattern() { return this.width >= 9 && this.height >= 7; }
  place_42_pattern() {
    const left = Math.floor(this.width / 2) - 3, top = Math.floor(this.height / 2) - 2;
    PATTERN_42.forEach((row, ry) => [...row].forEach((ch, rx) => {
      if (ch === "#") { const c = this.get_cell(left + rx, top + ry); c.is_pattern = true; c.visited = true; this.pattern_cells.push(c); }
    }));
  }
  is_open_block(x0, y0) {
    if (!this.in_bounds(x0, y0) || !this.in_bounds(x0 + 2, y0 + 2)) return false;
    for (let y = y0; y < y0 + 3; y++) for (let x = x0; x < x0 + 3; x++) {
      const c = this.get_cell(x, y);
      if (x < x0 + 2 && c.has_wall("E")) return false;
      if (y < y0 + 2 && c.has_wall("S")) return false;
    }
    return true;
  }
  creates_open_area(cell) {
    for (let y0 = cell.y - 2; y0 <= cell.y; y0++) for (let x0 = cell.x - 2; x0 <= cell.x; x0++) if (this.is_open_block(x0, y0)) return true;
    return false;
  }
  to_hex_rows() { return this.grid.map(row => row.map(c => c.to_hex()).join("")); }
  snapshotWalls() { return this.all_cells().map(c => c.to_hex()); }
  countPassages() {
    let n = 0;
    for (const c of this.all_cells()) { if (!c.has_wall("E") && this.neighbour(c, "E")) n++; if (!c.has_wall("S") && this.neighbour(c, "S")) n++; }
    return n;
  }
  countDeadEnds() { return this.all_cells().filter(c => !c.is_pattern && c.is_dead_end()).length; }
  loops() { return this.countPassages() - (this.width * this.height - this.pattern_cells.length) + 1; }
}

/* ----------------------------------------------------------------------- */
/* The Python sources shown on the left (copied from the repository).      */
/* ----------------------------------------------------------------------- */
const SRC_DFS = `def _carve_dfs(self) -> None:
    start = self.maze.get_cell(*self.entry)
    start.visited = True
    stack: list[Cell] = [start]
    while stack:
        current = stack[-1]
        candidates = self.maze.unvisited_neighbours(current)
        if candidates:
            direction, next_cell = self.rng.choice(candidates)
            self.maze.open_passage(current, direction)
            next_cell.visited = True
            stack.append(next_cell)
        else:
            stack.pop()`;

const SRC_BRAID = `def _braid(self) -> None:
    cells = self.maze.all_cells()
    self.rng.shuffle(cells)
    for cell in cells:
        if cell.is_pattern or not cell.is_dead_end():
            continue
        candidates: list[str] = []
        for direction in DIRECTIONS:
            other = self.maze.neighbour(cell, direction)
            if other is None or other.is_pattern:
                continue
            if cell.has_wall(direction):
                candidates.append(direction)
        self.rng.shuffle(candidates)
        for direction in candidates:
            self.maze.open_passage(cell, direction)
            other = self.maze.neighbour(cell, direction)
            if (self.maze.creates_open_area(cell)
                    or (other is not None
                        and self.maze.creates_open_area(other))):
                self.maze.close_passage(cell, direction)
            else:
                break`;

const SRC_BFS = `def find_shortest_path(maze, start, goal) -> list[str]:
    queue: deque[Cell] = deque([start])
    came_from: dict[Cell, Optional[tuple[Cell, str]]] = {start: None}

    while queue:
        current = queue.popleft()
        if current is goal:
            break
        for direction, neighbour in maze.open_neighbours(current):
            if neighbour not in came_from:
                came_from[neighbour] = (current, direction)
                queue.append(neighbour)

    if goal not in came_from:
        return []

    moves: list[str] = []
    cell = goal
    while cell is not start:
        previous = came_from[cell]
        if previous is None:
            break
        cell, direction = previous
        moves.append(direction)
    moves.reverse()
    return moves`;

const SRC_HEX = `WALL_BITS: dict[str, int] = {"N": 1, "E": 2, "S": 4, "W": 8}

def to_hex(self) -> str:
    value = 0
    for direction, bit in WALL_BITS.items():
        if self.walls[direction]:
            value = value | bit
    return format(value, "x")`;

/* ----------------------------------------------------------------------- */
/* Traced algorithms: generators yielding snapshots                         */
/* ----------------------------------------------------------------------- */
const P = c => `(${c.x},${c.y})`;

function* traceDfs(maze, rng, entry) {
  const snap = (line, note, extra) => ({
    line, note, walls: maze.snapshotWalls(),
    visited: maze.all_cells().map(c => c.visited),
    stack: stack.map(c => [c.x, c.y]), ...extra,
  });
  const stack = [];
  const start = maze.get_cell(entry[0], entry[1]);
  yield snap(2, `start = the entry cell ${P(start)}.`, { current: null, candidates: [] });
  start.visited = true;
  stack.push(start);
  yield snap(4, `The stack holds only the start. "visited" is a flag on the Cell object.`, { current: start, candidates: [] });
  let iterations = 0;
  while (stack.length) {
    iterations++;
    const current = stack[stack.length - 1];
    const candidates = maze.unvisited_neighbours(current);
    yield snap(7, `current = stack[-1] = ${P(current)}. Unvisited neighbours: ${candidates.length ? candidates.map(([d, c]) => `${d}->${P(c)}`).join(", ") : "none"}.`,
      { current, candidates: candidates.map(([, c]) => [c.x, c.y]), vars: { candidates: candidates.map(([d]) => d).join(", ") || "[]", iterations } });
    if (candidates.length) {
      const [direction, next_cell] = rng.choice(candidates);
      maze.open_passage(current, direction);
      next_cell.visited = true;
      stack.push(next_cell);
      yield snap(12, `Chose ${direction}: the wall between ${P(current)} and ${P(next_cell)} is opened on BOTH cells (open_passage), ${P(next_cell)} is marked visited and pushed. It becomes the new top.`,
        { current: next_cell, candidates: [], vars: { direction, next_cell: P(next_cell), iterations } });
    } else {
      stack.pop();
      yield snap(14, `${P(current)} has no unvisited neighbour -> dead-end. stack.pop() = BACKTRACK to ${stack.length ? P(stack[stack.length - 1]) : "nothing (finished)"}.`,
        { current: stack.length ? stack[stack.length - 1] : null, candidates: [], vars: { popped: P(current), iterations } });
    }
  }
  yield snap(5, `The stack is empty: every reachable cell was visited exactly once. ${maze.countPassages()} passages for ${maze.width * maze.height - maze.pattern_cells.length} cells = a tree (perfect maze). Dead-ends: ${maze.countDeadEnds()}.`,
    { current: null, candidates: [], done: true });
}

function runDfsSilently(maze, rng, entry) {
  const start = maze.get_cell(entry[0], entry[1]);
  start.visited = true;
  const stack = [start];
  while (stack.length) {
    const current = stack[stack.length - 1];
    const candidates = maze.unvisited_neighbours(current);
    if (candidates.length) {
      const [d, n] = rng.choice(candidates);
      maze.open_passage(current, d); n.visited = true; stack.push(n);
    } else stack.pop();
  }
}

function* traceBraid(maze, rng) {
  const snap = (line, note, extra) => ({
    line, note, walls: maze.snapshotWalls(),
    deadEnds: maze.all_cells().filter(c => !c.is_pattern && c.is_dead_end()).map(c => [c.x, c.y]),
    ...extra, vars: { loops: maze.loops(), dead_ends: maze.countDeadEnds(), ...(extra.vars || {}) },
  });
  yield snap(2, `Start from the perfect maze produced by DFS: ${maze.countDeadEnds()} dead-ends, ${maze.loops()} loops.`, { cell: null, candidates: [] });
  const cells = maze.all_cells();
  rng.shuffle(cells);
  yield snap(3, `All cells are put in a random order so the extra openings are spread over the whole maze.`, { cell: null, candidates: [] });
  let fixed = 0, reverted = 0;
  for (const cell of cells) {
    if (cell.is_pattern || !cell.is_dead_end()) continue;
    yield snap(5, `${P(cell)} has exactly one opening (${cell.open_directions()[0]}): it is a dead-end. Pattern cells and cells with 2+ openings are skipped silently.`,
      { cell, candidates: [], vars: { cell: P(cell) } });
    const candidates = [];
    for (const direction of Object.keys(DIRECTIONS)) {
      const other = maze.neighbour(cell, direction);
      if (other === null || other.is_pattern) continue;
      if (cell.has_wall(direction)) candidates.push(direction);
    }
    rng.shuffle(candidates);
    yield snap(14, `Closed walls that face a normal in-bounds cell: [${candidates.join(", ")}] (shuffled). Walls to the border or to a "42" cell are not candidates.`,
      { cell, candidates: candidates.map(d => { const o = maze.neighbour(cell, d); return [o.x, o.y]; }), vars: { cell: P(cell), candidates: candidates.join(", ") || "[] (nothing to do)" } });
    for (const direction of candidates) {
      maze.open_passage(cell, direction);
      const other = maze.neighbour(cell, direction);
      const bad = maze.creates_open_area(cell) || (other !== null && maze.creates_open_area(other));
      if (bad) {
        yield snap(18, `Opened ${direction} towards ${P(other)}... but that makes a fully open 3x3 area (corridor wider than 2). Revert.`,
          { cell, candidates: [], opened: [cell, other], vars: { cell: P(cell), direction, check: "3x3 open area -> True" } });
        maze.close_passage(cell, direction);
        reverted++;
        yield snap(21, `close_passage(${P(cell)}, ${direction}): the wall is back. Try the next candidate.`, { cell, candidates: [], vars: { cell: P(cell), direction, reverted } });
      } else {
        fixed++;
        yield snap(23, `Opened ${direction} towards ${P(other)}: the dead-end is gone and the maze has one more loop (loops = passages - cells + 1). break: one wall per dead-end is enough.`,
          { cell, candidates: [], opened: [cell, other], vars: { cell: P(cell), direction, check: "no open area -> keep", fixed } });
        break;
      }
    }
  }
  yield snap(4, `Finished: ${fixed} walls opened, ${reverted} reverted. Dead-ends left: ${maze.countDeadEnds()} (only those enclosed by the "42" can remain). Loops: ${maze.loops()}.`, { cell: null, candidates: [], done: true });
}

function runBraidSilently(maze, rng) {
  const cells = maze.all_cells(); rng.shuffle(cells);
  for (const cell of cells) {
    if (cell.is_pattern || !cell.is_dead_end()) continue;
    const cand = Object.keys(DIRECTIONS).filter(d => { const o = maze.neighbour(cell, d); return o && !o.is_pattern && cell.has_wall(d); });
    rng.shuffle(cand);
    for (const d of cand) {
      maze.open_passage(cell, d); const o = maze.neighbour(cell, d);
      if (maze.creates_open_area(cell) || (o && maze.creates_open_area(o))) maze.close_passage(cell, d); else break;
    }
  }
}

function* traceBfs(maze, entry, exit) {
  const start = maze.get_cell(entry[0], entry[1]), goal = maze.get_cell(exit[0], exit[1]);
  const queue = [start];
  const came_from = new Map([[start, null]]);
  const dist = new Map([[start, 0]]);
  const snap = (line, note, extra) => ({
    line, note, walls: maze.snapshotWalls(),
    queue: queue.map(c => [c.x, c.y]),
    reached: [...came_from.entries()].map(([c, from]) => [c.x, c.y, from ? from[0].x : -1, from ? from[0].y : -1, dist.get(c)]),
    ...extra, vars: { "len(queue)": queue.length, "len(came_from)": came_from.size, ...(extra.vars || {}) },
  });
  yield snap(3, `queue = deque([start]); came_from = {start: None}. The entry ${P(start)} is reached at distance 0.`, { current: null, path: [] });
  let found = false;
  while (queue.length) {
    const current = queue.shift();
    yield snap(5, `queue.popleft() -> current = ${P(current)} (distance ${dist.get(current)}). The oldest element leaves first: FIFO.`, { current, path: [], vars: { current: P(current), distance: dist.get(current) } });
    if (current === goal) {
      found = true;
      yield snap(7, `current is the exit: stop. Because BFS works by layers, no shorter path exists.`, { current, path: [], vars: { current: P(current) } });
      break;
    }
    const added = [];
    for (const [direction, neighbour] of maze.open_neighbours(current)) {
      if (!came_from.has(neighbour)) {
        came_from.set(neighbour, [current, direction]);
        dist.set(neighbour, dist.get(current) + 1);
        queue.push(neighbour);
        added.push(`${P(neighbour)} via ${direction}`);
      }
    }
    yield snap(11, added.length
      ? `Open neighbours not yet in came_from: ${added.join(", ")}. Each remembers (parent, direction) and is appended at the BACK of the queue.`
      : `Every open neighbour of ${P(current)} was already reached: nothing to add.`,
      { current, path: [], vars: { current: P(current), added: added.length } });
  }
  if (!found) { yield snap(15, `The exit was never reached: return [].`, { current: null, path: [], done: true }); return; }
  const moves = []; const pathCells = [[goal.x, goal.y]];
  let cell = goal;
  yield snap(17, `Path reconstruction: start at the exit and follow came_from backwards.`, { current: cell, path: pathCells.slice(), vars: { moves: "[]" } });
  while (cell !== start) {
    const previous = came_from.get(cell);
    if (previous === null) break;
    const [prevCell, direction] = previous;
    cell = prevCell; moves.push(direction); pathCells.push([cell.x, cell.y]);
    yield snap(23, `came_from[${P(pathCells.length >= 2 ? maze.get_cell(...pathCells[pathCells.length - 2]) : cell)}] = (${P(cell)}, "${direction}") -> moves.append("${direction}").`,
      { current: cell, path: pathCells.slice(), vars: { moves: `[${moves.map(m => `"${m}"`).join(", ")}]`, "cell": P(cell) } });
  }
  moves.reverse();
  yield snap(25, `moves.reverse() -> "${moves.join("")}" (${moves.length} moves). This string is written in the output file.`, { current: null, path: pathCells.slice(), vars: { moves: `"${moves.join("")}"`, length: moves.length }, done: true });
}

/* ----------------------------------------------------------------------- */
/* Drawing                                                                  */
/* ----------------------------------------------------------------------- */
const COL = {
  bg: "#0b1016", wall: "#dfe7ef", visited: "#2f4858", stack: "#a86b3c", current: "#f4a261",
  cand: "#4cc9f0", pattern: "#555b63", entry: "#d946ef", exit: "#ef4444", path: "#22d3ee",
  queue: "#6d5bd0", opened: "#7bd389", dead: "#8b2f2f", text: "#e6edf3",
};

function layout(canvas, maze) {
  const pad = 14;
  const size = Math.floor(Math.min((canvas.width - 2 * pad) / maze.width, (canvas.height - 2 * pad) / maze.height));
  const ox = Math.floor((canvas.width - size * maze.width) / 2), oy = Math.floor((canvas.height - size * maze.height) / 2);
  return { size, ox, oy };
}

function drawMaze(canvas, maze, snap, opts) {
  const ctx = canvas.getContext("2d");
  const { size, ox, oy } = layout(canvas, maze);
  ctx.fillStyle = COL.bg; ctx.fillRect(0, 0, canvas.width, canvas.height);
  const cells = maze.all_cells();
  const fill = (x, y, colour, inset = 0) => { ctx.fillStyle = colour; ctx.fillRect(ox + x * size + inset, oy + y * size + inset, size - 2 * inset, size - 2 * inset); };
  const same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1];

  // cell backgrounds
  cells.forEach((c, i) => {
    if (c.is_pattern) { fill(c.x, c.y, COL.pattern); return; }
    if (snap.visited && snap.visited[i]) fill(c.x, c.y, COL.visited);
  });
  if (snap.reached) snap.reached.forEach(([x, y, , , d]) => {
    const maxD = Math.max(1, ...snap.reached.map(r => r[4]));
    const t = d / maxD; fill(x, y, `hsl(${200 - 150 * t}, 55%, ${28 + 10 * t}%)`);
  });
  if (snap.queue) snap.queue.forEach(([x, y]) => fill(x, y, COL.queue));
  if (snap.stack) snap.stack.forEach(([x, y]) => fill(x, y, COL.stack));
  if (snap.deadEnds) snap.deadEnds.forEach(([x, y]) => fill(x, y, COL.dead, 1));
  if (snap.path) snap.path.forEach(([x, y]) => fill(x, y, COL.path, Math.floor(size * 0.28)));
  if (snap.opened) snap.opened.forEach(c => fill(c.x, c.y, COL.opened, Math.floor(size * 0.2)));
  const cur = snap.current || snap.cell;
  if (cur) fill(cur.x, cur.y, COL.current);
  if (opts.entry) fill(opts.entry[0], opts.entry[1], COL.entry, Math.floor(size * 0.3));
  if (opts.exit) fill(opts.exit[0], opts.exit[1], COL.exit, Math.floor(size * 0.3));

  // came_from arrows
  if (snap.reached) {
    ctx.strokeStyle = "rgba(255,255,255,.65)"; ctx.lineWidth = 1.5;
    snap.reached.forEach(([x, y, fx, fy]) => {
      if (fx < 0) return;
      const cx = ox + x * size + size / 2, cy = oy + y * size + size / 2;
      const dx = Math.sign(fx - x) * size * 0.3, dy = Math.sign(fy - y) * size * 0.3;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + dx, cy + dy); ctx.stroke();
      ctx.beginPath(); ctx.arc(cx + dx, cy + dy, 2.2, 0, Math.PI * 2); ctx.fillStyle = "#fff"; ctx.fill();
    });
  }

  // walls (from the snapshot so stepping back works)
  ctx.strokeStyle = COL.wall; ctx.lineWidth = Math.max(2, size / 9); ctx.lineCap = "square";
  cells.forEach((c, i) => {
    const bits = parseInt(snap.walls[i], 16);
    const x0 = ox + c.x * size, y0 = oy + c.y * size, x1 = x0 + size, y1 = y0 + size;
    ctx.beginPath();
    if (bits & 1) { ctx.moveTo(x0, y0); ctx.lineTo(x1, y0); }
    if (bits & 2) { ctx.moveTo(x1, y0); ctx.lineTo(x1, y1); }
    if (bits & 4) { ctx.moveTo(x0, y1); ctx.lineTo(x1, y1); }
    if (bits & 8) { ctx.moveTo(x0, y0); ctx.lineTo(x0, y1); }
    ctx.stroke();
  });

  // candidates (dashed)
  if (snap.candidates && snap.candidates.length) {
    ctx.strokeStyle = COL.cand; ctx.setLineDash([5, 4]); ctx.lineWidth = 2;
    snap.candidates.forEach(([x, y]) => ctx.strokeRect(ox + x * size + 4, oy + y * size + 4, size - 8, size - 8));
    ctx.setLineDash([]);
  }

  // coordinates / hex digits
  if (opts.labels && size >= 26) {
    ctx.fillStyle = "rgba(230,237,243,.75)"; ctx.font = `${Math.max(9, size / 3.4)}px monospace`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    cells.forEach((c, i) => {
      const label = opts.labels === "hex" ? snap.walls[i] : `${c.x},${c.y}`;
      if (!same([c.x, c.y], opts.entry) && !same([c.x, c.y], opts.exit)) ctx.fillText(label, ox + c.x * size + size / 2, oy + c.y * size + size / 2);
    });
  }
}

/* ----------------------------------------------------------------------- */
/* Code panel + state panel helpers                                         */
/* ----------------------------------------------------------------------- */
function renderCode(pre, source, activeLine) {
  pre.innerHTML = source.split("\n").map((text, i) =>
    `<div class="code-line${i + 1 === activeLine ? " active" : ""}"><span class="ln">${i + 1}</span><span>${escapeHtml(text)}</span></div>`).join("");
  const act = pre.querySelector(".active"); if (act) act.scrollIntoView({ block: "nearest" });
}
function escapeHtml(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function renderVars(el, vars) {
  el.innerHTML = `<div class="kv">${Object.entries(vars || {}).map(([k, v]) => `<span class="k">${k}</span><span class="v">${escapeHtml(String(v))}</span>`).join("")}</div>`;
}
function renderList(el, items, topClass, reverse) {
  const arr = reverse ? [...items].reverse() : items;
  el.innerHTML = arr.map((p, i) => `<span class="item${i === 0 ? " " + topClass : ""}">(${p[0]},${p[1]})</span>`).join("") || `<span class="hint">empty</span>`;
}

/* ----------------------------------------------------------------------- */
/* Player                                                                   */
/* ----------------------------------------------------------------------- */
const state = { tab: "dfs", steps: [], index: 0, timer: null, maze: null, entry: [0, 0], exit: [0, 0] };
const $ = id => document.getElementById(id);

function readControls() {
  const w = Math.max(2, Math.min(16, +$("ctl-width").value || 9));
  const h = Math.max(2, Math.min(12, +$("ctl-height").value || 7));
  $("ctl-width").value = w; $("ctl-height").value = h;
  return { w, h, seed: +$("ctl-seed").value || 0, pattern: $("ctl-pattern").checked, braided: $("ctl-braided").checked };
}

function buildMaze(c) {
  const maze = new Maze(c.w, c.h);
  if (c.pattern && maze.can_hold_pattern()) maze.place_42_pattern();
  return maze;
}

function generateSteps() {
  stopPlay();
  const c = readControls();
  state.entry = [0, 0]; state.exit = [c.w - 1, c.h - 1];
  const rng = new Random(c.seed);
  const maze = buildMaze(c);
  state.maze = maze;
  let gen;
  if (state.tab === "dfs") gen = traceDfs(maze, rng, state.entry);
  else if (state.tab === "braid") { runDfsSilently(maze, rng, state.entry); gen = traceBraid(maze, rng); }
  else { runDfsSilently(maze, rng, state.entry); if (c.braided) runBraidSilently(maze, rng); gen = traceBfs(maze, state.entry, state.exit); }
  state.steps = [...gen];
  state.index = 0;
  show();
  refreshHexMaze();   // keep tab 4 in sync with the same seed / size
}

function show() {
  const s = state.steps[state.index]; if (!s) return;
  const t = state.tab;
  $("ctl-counter").textContent = `step ${state.index + 1} / ${state.steps.length}`;
  const src = { dfs: SRC_DFS, braid: SRC_BRAID, bfs: SRC_BFS }[t];
  renderCode($(`code-${t}`), src, s.line);
  drawMaze($(`canvas-${t}`), state.maze, s, { entry: state.entry, exit: t === "bfs" ? state.exit : null, labels: "coords" });
  $(`note-${t}`).innerHTML = `<span class="tag">line ${s.line}</span>${escapeHtml(s.note)}`;
  if (t === "dfs") {
    const cells = state.maze.all_cells();
    const normal = cells.filter(c => !c.is_pattern).length;
    const carved = s.visited.filter((v, i) => v && !cells[i].is_pattern).length;
    renderVars($("state-dfs"), { current: s.current ? P(s.current) : "None", "len(stack)": s.stack.length,
      visited: `${carved} / ${normal} cells (+ ${cells.length - normal} pattern cells pre-marked)`, ...(s.vars || {}) });
    renderList($("stack-dfs"), s.stack, "top", true);
  } else if (t === "braid") {
    renderVars($("state-braid"), s.vars);
  } else {
    renderVars($("state-bfs"), s.vars);
    renderList($("queue-bfs"), s.queue, "front", false);
  }
}

function goTo(i) { state.index = Math.max(0, Math.min(state.steps.length - 1, i)); show(); if (state.index === state.steps.length - 1) stopPlay(); }
function stopPlay() { if (state.timer) { clearInterval(state.timer); state.timer = null; $("ctl-play").innerHTML = "&#9654;"; } }
function togglePlay() {
  if (state.timer) return stopPlay();
  if (state.index >= state.steps.length - 1) state.index = 0;
  $("ctl-play").innerHTML = "&#10074;&#10074;";
  state.timer = setInterval(() => goTo(state.index + 1), +$("ctl-speed").value);
}

/* ----------------------------------------------------------------------- */
/* Hex tab                                                                  */
/* ----------------------------------------------------------------------- */
const hexCell = new Cell(0, 0);
function drawHexCell() {
  const cv = $("canvas-hexcell"), ctx = cv.getContext("2d");
  ctx.fillStyle = COL.bg; ctx.fillRect(0, 0, cv.width, cv.height);
  const m = 40, x0 = m, y0 = m, x1 = cv.width - m, y1 = cv.height - m;
  const segs = { N: [x0, y0, x1, y0], E: [x1, y0, x1, y1], S: [x0, y1, x1, y1], W: [x0, y0, x0, y1] };
  ctx.lineWidth = 10; ctx.lineCap = "square";
  for (const [d, [ax, ay, bx, by]] of Object.entries(segs)) {
    ctx.strokeStyle = hexCell.walls[d] ? COL.wall : "#2a3542"; ctx.setLineDash(hexCell.walls[d] ? [] : [6, 6]);
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
  }
  ctx.setLineDash([]);
  ctx.fillStyle = COL.text; ctx.font = "13px monospace"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillText("N (1)", cv.width / 2, 16); ctx.fillText("S (4)", cv.width / 2, cv.height - 16);
  ctx.textAlign = "left"; ctx.fillText("W (8)", 2, cv.height / 2);
  ctx.textAlign = "right"; ctx.fillText("E (2)", cv.width - 2, cv.height / 2);
  ctx.textAlign = "center";
  ctx.font = "bold 48px monospace"; ctx.fillStyle = COL.current; ctx.fillText(hexCell.to_hex(), cv.width / 2, cv.height / 2);

  const bits = Object.entries(WALL_BITS);
  $("hex-table").innerHTML = `<tr><th>wall</th>${bits.map(([d]) => `<th>${d}</th>`).join("")}<th>sum</th><th>hex</th></tr>
    <tr><td>bit value</td>${bits.map(([, b]) => `<td>${b}</td>`).join("")}<td></td><td></td></tr>
    <tr><td>closed?</td>${bits.map(([d]) => `<td class="${hexCell.walls[d] ? "on" : "off"}">${hexCell.walls[d] ? 1 : 0}</td>`).join("")}
    <td>${parseInt(hexCell.to_hex(), 16)}</td><td>"${hexCell.to_hex()}"</td></tr>`;
  let value = 0; const lines = ["value = 0"];
  for (const [d, bit] of bits) {
    if (hexCell.walls[d]) { const before = value; value |= bit; lines.push(`${d}: value = ${before} | ${bit}  ->  ${before.toString(2).padStart(4, "0")} | ${bit.toString(2).padStart(4, "0")} = ${value.toString(2).padStart(4, "0")} (${value})`); }
    else lines.push(`${d}: open, skip`);
  }
  lines.push(`format(${value}, "x") -> "${value.toString(16)}"`);
  $("hex-steps").textContent = lines.join("\n");
  $("hex-code").textContent = `cell.walls = ${JSON.stringify(hexCell.walls).replace(/"/g, "'").replace(/true/g, "True").replace(/false/g, "False").replace(/,/g, ", ").replace(/:/g, ": ")}\ncell.to_hex() == "${hexCell.to_hex()}"   # binary ${value.toString(2).padStart(4, "0")} (W S E N)`;
}
function hexCellClick(ev) {
  const cv = $("canvas-hexcell"), r = cv.getBoundingClientRect();
  const x = (ev.clientX - r.left) * cv.width / r.width, y = (ev.clientY - r.top) * cv.height / r.height;
  const m = 40, w = cv.width, h = cv.height;
  const dN = Math.abs(y - m), dS = Math.abs(y - (h - m)), dW = Math.abs(x - m), dE = Math.abs(x - (w - m));
  const min = Math.min(dN, dS, dW, dE);
  const d = min === dN ? "N" : min === dS ? "S" : min === dW ? "W" : "E";
  hexCell.walls[d] = !hexCell.walls[d];
  drawHexCell();
}
let hexMaze = null, hexHover = null;
function refreshHexMaze() {
  const c = readControls(); const rng = new Random(c.seed);
  hexMaze = buildMaze(c); runDfsSilently(hexMaze, rng, [0, 0]); if (c.braided) runBraidSilently(hexMaze, rng);
  drawHexMaze();
}
function drawHexMaze() {
  if (!hexMaze) return;
  const cv = $("canvas-hexmaze");
  const snap = { walls: hexMaze.snapshotWalls(), current: hexHover };
  drawMaze(cv, hexMaze, snap, { labels: "hex" });
  const rows = hexMaze.to_hex_rows();
  let text = rows.join("\n") + `\n\n0,0\n${hexMaze.width - 1},${hexMaze.height - 1}\n<path>`;
  if (hexHover) {
    const w = hexHover.walls, closed = Object.keys(w).filter(d => w[d]);
    text += `\n\n# hovered cell (${hexHover.x},${hexHover.y}) -> row ${hexHover.y}, column ${hexHover.x} of the file\n# closed walls: ${closed.join(" ") || "none"} -> ${closed.map(d => WALL_BITS[d]).join(" + ") || 0} = "${hexHover.to_hex()}"`;
  }
  $("hex-file").textContent = text;
}
function hexMazeHover(ev) {
  if (!hexMaze) return;
  const cv = $("canvas-hexmaze"), r = cv.getBoundingClientRect();
  const { size, ox, oy } = layout(cv, hexMaze);
  const x = Math.floor(((ev.clientX - r.left) * cv.width / r.width - ox) / size), y = Math.floor(((ev.clientY - r.top) * cv.height / r.height - oy) / size);
  hexHover = hexMaze.in_bounds(x, y) ? hexMaze.get_cell(x, y) : null;
  drawHexMaze();
}

/* ----------------------------------------------------------------------- */
/* Architecture tab (Mermaid)                                               */
/* ----------------------------------------------------------------------- */
const MERMAID_CLASS = `classDiagram
    direction TB
    class Cell {
        +int x
        +int y
        +dict walls
        +bool visited
        +bool is_pattern
        +has_wall(d) bool
        +open_wall(d)
        +close_wall(d)
        +open_directions() list
        +is_dead_end() bool
        +to_hex() str
    }
    class Maze {
        +int width
        +int height
        +list grid
        +list pattern_cells
        +get_cell(x, y) Cell
        +neighbour(cell, d) Cell
        +open_passage(cell, d)
        +close_passage(cell, d)
        +unvisited_neighbours(cell) list
        +open_neighbours(cell) list
        +place_42_pattern()
        +is_open_block(x0, y0) bool
        +creates_open_area(cell) bool
        +to_hex_rows() list
    }
    class MazeGenerator {
        +int width
        +int height
        +tuple entry
        +tuple exit
        +bool perfect
        +int seed
        +Random rng
        +Maze maze
        +list path
        +bool has_pattern
        +generate() Maze
        +solve() list
        -_carve_dfs()
        -_braid()
    }
    class solver {
        <<module>>
        +find_shortest_path(maze, start, goal) list
    }
    class Config {
        +int width
        +int height
        +tuple entry
        +tuple exit
        +str output_file
        +bool perfect
        +int seed
        +from_file(path)$ Config
    }
    class TerminalDisplay {
        +int colour_index
        +bool show_path
        +rotate_colours() str
        +toggle_path() bool
        +render(maze, entry, exit, moves) str
    }
    class output {
        <<module>>
        +write_maze_file(path, maze, entry, exit, moves)
    }
    class App {
        +Config config
        +TerminalDisplay display
        +int seed
        +MazeGenerator generator
        +regenerate()
        +show()
        +run() int
    }
    Maze *-- Cell : grid (w x h)
    MazeGenerator *-- Maze : builds
    MazeGenerator ..> solver : uses
    App *-- Config
    App *-- TerminalDisplay
    App *-- MazeGenerator
    App ..> output : uses
    TerminalDisplay ..> Maze : reads
    output ..> Maze : reads`;

const MERMAID_SEQ = `sequenceDiagram
    actor User
    participant Main as a_maze_ing.main()
    participant Cfg as Config
    participant App
    participant Gen as MazeGenerator
    participant Sol as solver
    participant Out as output
    participant Disp as TerminalDisplay
    User->>Main: python3 a_maze_ing.py config.txt
    Main->>Cfg: Config.from_file()
    Cfg-->>Main: Config or ConfigError
    Main->>App: App(config)
    App->>Gen: MazeGenerator(...).generate()
    Gen->>Gen: place_42_pattern, _carve_dfs, (_braid)
    Gen->>Sol: find_shortest_path()
    Sol-->>Gen: moves
    App->>Out: write_maze_file()
    loop until 4 / Ctrl-D
        App->>Disp: render()
        Disp-->>User: coloured maze + menu
        User->>App: 1 regenerate / 2 path / 3 colours / 4 quit
    end`;

const MERMAID_SOURCES = { "mermaid-class": MERMAID_CLASS, "mermaid-seq": MERMAID_SEQ };
let mermaidRendered = false;

// Called the first time the Architecture tab is shown. Rendering while the
// section is still display:none makes Firefox measure text as 0 x 0, which
// breaks Mermaid's layout, so we wait until the section is visible.
async function renderMermaid() {
  if (mermaidRendered) return;
  mermaidRendered = true;
  if (typeof mermaid === "undefined") { console.warn("mermaid library not loaded (offline?)"); return; }
  mermaid.initialize({ startOnLoad: false, theme: "default" });
  // Render one at a time so a failure in one diagram leaves the other intact
  // and shows the source text instead of Mermaid's "Syntax error" bomb.
  for (const id in MERMAID_SOURCES) {
    const el = $(id);
    try {
      const { svg, bindFunctions } = await mermaid.render(`${id}-svg`, MERMAID_SOURCES[id]);
      el.innerHTML = svg;
      if (bindFunctions) bindFunctions(el);
    } catch (e) {
      console.error(`mermaid failed for ${id}:`, e && e.message ? e.message : e, e);
      el.textContent = MERMAID_SOURCES[id];
    }
  }
}

/* ----------------------------------------------------------------------- */
/* Wiring                                                                   */
/* ----------------------------------------------------------------------- */
function selectTab(name) {
  state.tab = name; stopPlay();
  document.querySelectorAll("#tabs button").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
  document.querySelectorAll("section.tab").forEach(s => s.classList.toggle("active", s.id === `tab-${name}`));
  const traced = ["dfs", "braid", "bfs"].includes(name);
  $("controls").classList.toggle("hidden", !traced && name !== "hex");
  $("ctl-braid-wrap").classList.toggle("hidden", !(name === "bfs" || name === "hex"));
  $("ctl-player").classList.toggle("hidden", !traced);
  if (traced) generateSteps();
  if (name === "hex") { drawHexCell(); refreshHexMaze(); }
  if (name === "arch") requestAnimationFrame(() => renderMermaid());
}

document.querySelectorAll("#tabs button").forEach(b => b.addEventListener("click", () => selectTab(b.dataset.tab)));
$("ctl-generate").addEventListener("click", () => { if (state.tab === "hex") refreshHexMaze(); else generateSteps(); });
$("ctl-first").addEventListener("click", () => goTo(0));
$("ctl-prev").addEventListener("click", () => goTo(state.index - 1));
$("ctl-next").addEventListener("click", () => goTo(state.index + 1));
$("ctl-last").addEventListener("click", () => goTo(state.steps.length - 1));
$("ctl-play").addEventListener("click", togglePlay);
$("ctl-speed").addEventListener("input", () => { $("ctl-speed-val").textContent = `${$("ctl-speed").value} ms`; if (state.timer) { stopPlay(); togglePlay(); } });
["ctl-width", "ctl-height", "ctl-seed", "ctl-pattern", "ctl-braided"].forEach(id => $(id).addEventListener("change", () => { if (state.tab === "hex") refreshHexMaze(); else generateSteps(); }));
document.addEventListener("keydown", ev => {
  if (ev.target.tagName === "INPUT") return;
  if (!["dfs", "braid", "bfs"].includes(state.tab)) return;
  if (ev.key === "ArrowRight") goTo(state.index + 1);
  else if (ev.key === "ArrowLeft") goTo(state.index - 1);
  else if (ev.key === "Home") goTo(0);
  else if (ev.key === "End") goTo(state.steps.length - 1);
  else if (ev.key === " ") { ev.preventDefault(); togglePlay(); }
});
$("canvas-hexcell").addEventListener("click", hexCellClick);
$("canvas-hexmaze").addEventListener("mousemove", hexMazeHover);
$("canvas-hexmaze").addEventListener("mouseleave", () => { hexHover = null; drawHexMaze(); });

renderCode($("code-hex"), SRC_HEX, 0);
drawHexCell();
for (const id in MERMAID_SOURCES) $(id).textContent = MERMAID_SOURCES[id];
// Optional URL parameters, e.g. index.html?tab=bfs&step=40&seed=7
const params = new URLSearchParams(location.search);
if (params.get("seed")) $("ctl-seed").value = params.get("seed");
selectTab(["dfs", "braid", "bfs", "hex", "concepts", "arch"].includes(params.get("tab")) ? params.get("tab") : "dfs");
if (params.get("step")) goTo(+params.get("step") - 1);
