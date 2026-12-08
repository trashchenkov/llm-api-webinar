const test = require("node:test");
const assert = require("node:assert/strict");
const { createGame } = require("./browser-harness.cjs");

test("Ctrl+Z отменяет ход, которым игрок выиграл", () => {
  const game = createGame();
  game.press("ArrowRight");
  game.press("ArrowRight");
  const beforeWin = game.snapshot();

  game.press("ArrowRight");
  assert.deepEqual(game.snapshot(), {
    player: "2,4", box: "2,5", moves: 3, status: "Победа!",
  });

  game.press("z", { ctrlKey: true });
  assert.deepEqual(game.snapshot(), beforeWin);
});
