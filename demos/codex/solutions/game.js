const ROWS = 5;
const COLS = 7;
const WALLS = new Set(["1,4", "3,2"]);
const DIRECTIONS = {
  ArrowUp: [-1, 0],
  ArrowDown: [1, 0],
  ArrowLeft: [0, -1],
  ArrowRight: [0, 1],
};

const same = (a, b) => a.row === b.row && a.col === b.col;
const step = (point, [dr, dc]) => ({ row: point.row + dr, col: point.col + dc });
const wall = ({ row, col }) =>
  row <= 0 || row >= ROWS - 1 || col <= 0 || col >= COLS - 1 || WALLS.has(`${row},${col}`);

function start() {
  return { player: { row: 2, col: 1 }, box: { row: 2, col: 3 }, target: { row: 2, col: 5 }, moves: 0, won: false };
}

function move(state, key) {
  const direction = DIRECTIONS[key];
  if (!direction || state.won) return state;
  const player = step(state.player, direction);
  if (wall(player)) return state;
  let box = state.box;
  if (same(player, box)) {
    box = step(box, direction);
    if (wall(box)) return state;
  }
  return { ...state, player, box, moves: state.moves + 1, won: same(box, state.target) };
}

function mount(document) {
  let state = start();
  const history = [];
  const board = document.querySelector("#board");
  const moves = document.querySelector("#moves");
  const status = document.querySelector("#status");
  const reset = document.querySelector("#reset");

  function render() {
    const tiles = [];
    for (let row = 0; row < ROWS; row++) {
      for (let col = 0; col < COLS; col++) {
        const point = { row, col };
        const tile = document.createElement("div");
        tile.className = "tile";
        if (wall(point)) tile.classList.add("wall");
        if (same(point, state.target)) tile.classList.add("target");
        if (same(point, state.player)) tile.dataset.piece = "player";
        if (same(point, state.box)) tile.dataset.piece = "box";
        tile.dataset.position = `${row},${col}`;
        tile.textContent = same(point, state.player) ? "🧍" : same(point, state.box) ? "📦" : "";
        tiles.push(tile);
      }
    }
    board.replaceChildren(...tiles);
    moves.textContent = state.moves;
    status.textContent = state.won ? "Победа!" : "";
  }

  document.addEventListener("keydown", (event) => {
    const undo = (event.ctrlKey || event.metaKey) &&
      event.key.toLowerCase() === "z" && !event.shiftKey && !event.altKey;
    if (undo) {
      event.preventDefault();
      if (history.length > 0) {
        state = history.pop();
        render();
      }
      return;
    }
    if (!(event.key in DIRECTIONS)) return;
    event.preventDefault();
    const next = move(state, event.key);
    // Движение в стену не меняет состояние и не создаёт запись в истории.
    if (next !== state) {
      history.push(state);
      state = next;
      render();
    }
  });
  reset.addEventListener("click", () => {
    history.length = 0;
    state = start();
    render();
  });
  render();
}

if (typeof module !== "undefined") module.exports = { start, move };
if (typeof document !== "undefined") mount(document);
