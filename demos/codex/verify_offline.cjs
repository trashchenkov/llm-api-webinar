const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");
const { readFileSync } = require("node:fs");
const vm = require("node:vm");

const src = readFileSync(path.join(process.argv[2] || process.env.CASE_DIR, "game.js"), "utf8");

function setup() {
  const events = {};
  const selectors = Object.fromEntries(["#board", "#moves", "#status", "#reset"].map(x => [x, {
    children: [],
    textContent: "",
    replaceChildren(...children) { this.children = children; },
    addEventListener(type, callback) { events[type] = callback; },
  }]));
  const document = {
    querySelector: selector => selectors[selector],
    createElement: () => ({ dataset: {}, textContent: "", classList: { add() {} } }),
    addEventListener: (type, callback) => { events[type] = callback; },
  };
  vm.runInNewContext(src, { document }, { timeout: 700 });
  const locate = piece => selectors["#board"].children.find(tile => tile.dataset.piece === piece).dataset.position;
  const state = () => [locate("player"), locate("box"), String(selectors["#moves"].textContent), selectors["#status"].textContent];
  const send = (key, modifiers) => {
    let prevented = false;
    events.keydown({ key, code: key.toLowerCase() === "z" ? "KeyZ" : key, preventDefault() { prevented = true; }, ...modifiers });
    return prevented;
  };
  return {
    state, reset: () => events.click(), right: () => send("ArrowRight"), down: () => send("ArrowDown"),
    undo: () => send("z", { ctrlKey: true }), macUndo: () => send("z", { metaKey: true }),
  };
}

const initial = ["2,1", "2,3", "0", ""];
const first = ["2,2", "2,3", "1", ""];
const pushed = ["2,3", "2,4", "2", ""];
test("Ctrl+Z reverses a win and restores the player, box, counter and status", () => {
  const g = setup();
  g.right(); g.right(); g.right();
  assert.deepEqual(g.state(), ["2,4", "2,5", "3", "Победа!"]);
  assert.equal(g.undo(), true, "browser default is prevented");
  assert.deepEqual(g.state(), pushed);
});
test("Consecutive Ctrl+Z reverses multiple steps and stops at the initial state", () => {
  const g = setup();
  g.right(); g.right(); g.right();
  g.undo(); g.undo();
  assert.deepEqual(g.state(), first);
  g.undo(); g.undo();
  assert.deepEqual(g.state(), initial);
});
test("A blocked move is not added to the undo history", () => {
  const g = setup();
  g.right(); g.down();
  assert.deepEqual(g.state(), first);
  g.undo();
  assert.deepEqual(g.state(), initial);
});
test("Cmd+Z works and Reset discards the old undo history", () => {
  const g = setup();
  g.right(); g.right(); g.macUndo();
  assert.deepEqual(g.state(), first);
  g.reset(); g.undo();
  assert.deepEqual(g.state(), initial);
});
