const test = require("node:test");
const assert = require("node:assert/strict");
const { start, move, undo } = require("./game.js");

test("arrows move the player and move counter", () => {
  assert.deepEqual(move(start(), "ArrowRight").player, { row: 2, col: 2 });
  assert.equal(move(start(), "ArrowRight").moves, 1);
});

test("undo restores player, box, move counter and victory flag", () => {
  const afterPush = move(move(start(), "ArrowRight"), "ArrowRight");
  const won = move(afterPush, "ArrowRight");
  assert.equal(won.won, true);
  const restored = undo(won);
  for (const key of ["player", "box", "moves", "won"]) {
    assert.deepEqual(restored[key], afterPush[key], key);
  }
});
