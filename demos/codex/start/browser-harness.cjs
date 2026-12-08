const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

// Just the DOM operations this game uses. The test still runs game.js and its
// real key handler; it does not call the game's move or undo functions.
function createGame() {
  const listeners = new Map();
  const buttonListeners = new Map();
  const board = { tiles: [], replaceChildren(...tiles) { this.tiles = tiles; } };
  const moves = { textContent: "" };
  const status = { textContent: "" };
  const reset = {
    addEventListener(type, fn) { buttonListeners.set(type, fn); },
  };
  const elements = new Map([["#board", board], ["#moves", moves], ["#status", status], ["#reset", reset]]);
  const document = {
    querySelector(selector) { return elements.get(selector); },
    createElement() { return { dataset: {}, textContent: "", classList: { add() {} } }; },
    addEventListener(type, fn) { listeners.set(type, fn); },
  };
  const source = fs.readFileSync(path.join(__dirname, "game.js"), "utf8");
  vm.runInNewContext(source, { document }, { filename: "game.js", timeout: 1000 });
  return {
    press(key, { ctrlKey = false, metaKey = false, shiftKey = false, altKey = false } = {}) {
      let prevented = false;
      const code = /^[a-z]$/i.test(key) ? "Key" + key.toUpperCase() : key;
      listeners.get("keydown")({
        key, code, ctrlKey, metaKey, shiftKey, altKey,
        preventDefault() { prevented = true; },
      });
      return prevented;
    },
    reset() { buttonListeners.get("click")(); },
    snapshot() {
      const position = (piece) => board.tiles.find((tile) => tile.dataset.piece === piece).dataset.position;
      return {
        player: position("player"),
        box: position("box"),
        moves: Number(moves.textContent),
        status: status.textContent,
      };
    },
  };
}

module.exports = { createGame };
