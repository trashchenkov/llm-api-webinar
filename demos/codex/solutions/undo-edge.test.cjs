const test = require("node:test");
const assert = require("node:assert/strict");
const { createGame } = require("./browser-harness.cjs");

test("Cmd+Z также отменяет победный ход", () => {
  const game = createGame();
  game.press("ArrowRight");
  game.press("ArrowRight");
  const beforeWin = game.snapshot();
  game.press("ArrowRight");
  assert.equal(game.press("z", { metaKey: true }), true);
  assert.deepEqual(game.snapshot(), beforeWin);
});

test("Попытка пройти в стену не добавляет ход в историю", () => {
  const game = createGame();
  const initial = game.snapshot();
  game.press("ArrowRight");
  game.press("ArrowDown");
  game.press("z", { ctrlKey: true });
  assert.deepEqual(game.snapshot(), initial);
});

test("Кнопка Заново очищает историю", () => {
  const game = createGame();
  const initial = game.snapshot();
  game.press("ArrowRight");
  game.reset();
  game.press("z", { ctrlKey: true });
  assert.deepEqual(game.snapshot(), initial);
});
