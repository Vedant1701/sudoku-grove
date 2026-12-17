// Compiled from engine.py by build.py
export function random_index(rng, n) {
  rng[0] = ((rng[0] * 48271) % 2147483647);
  return (rng[0] % n);
}
export function shuffled(size, rng) {
  let i, items, j;
  items = [];
  for (i=0; i<size; i++) {
    j = random_index(rng, (i + 1));
    items.push(i);
    items[i] = items[j];
    items[j] = i;
  }
  return items;
}
export function box(i) {
  return ((Math.floor(i / 27) * 3) + Math.floor((i % 9) / 3));
}
export function related(i, j) {
  return ((Math.floor(i / 9) === Math.floor(j / 9)) || ((i % 9) === (j % 9)) || (box(i) === box(j)));
}
export function mark(used, i, bit) {
  used[Math.floor(i / 9)] ^= bit;
  used[(9 + (i % 9))] ^= bit;
  used[(18 + box(i))] ^= bit;
}
export function search(cells, used, rng, fill, singles) {
  let best, bit, bits, choices, count, digit, found, i, options, spot, start, step;
  best = 10;
  spot = (-1);
  options = 0;
  for (i=0; i<81; i++) {
    if ((cells[i] === 0)) {
      choices = (1022 & (~((used[Math.floor(i / 9)] | used[(9 + (i % 9))]) | used[(18 + box(i))])));
      if ((!choices)) {
        return 0;
      }
      count = 0;
      bits = choices;
      while (bits) {
        bits &= (bits - 1);
        count += 1;
      }
      if ((count < best)) {
        best = count;
        spot = i;
        options = choices;
        if ((count === 1)) {
          break;
        }
      }
    }
  }
  if ((spot === (-1))) {
    return 1;
  }
  if ((singles && (best > 1))) {
    return 2;
  }
  start = 0;
  if (fill) {
    start = random_index(rng, 9);
  }
  found = 0;
  for (step=0; step<9; step++) {
    digit = (((start + step) % 9) + 1);
    bit = (1 << digit);
    if ((bit & options)) {
      cells[spot] = digit;
      mark(used, spot, bit);
      found += search(cells, used, rng, fill, singles);
      if ((fill && found)) {
        return 1;
      }
      cells[spot] = 0;
      mark(used, spot, bit);
      if ((found >= 2)) {
        return 2;
      }
    }
  }
  return found;
}
export function puzzle(level, seed) {
  let answer, cells, digit, i, left, rng, target, used;
  rng = [seed];
  cells = Array(81).fill(0);
  used = Array(27).fill(0);
  search(cells, used, rng, true, false);
  answer = cells.slice();
  target = [41, 33, 27][level];
  left = 81;
  for (i of shuffled(81, rng)) {
    digit = cells[i];
    cells[i] = 0;
    mark(used, i, (1 << digit));
    if ((search(cells, used, rng, false, (level === 0)) === 1)) {
      left -= 1;
      if ((left === target)) {
        break;
      }
    } else {
      cells[i] = digit;
      mark(used, i, (1 << digit));
    }
  }
  return [cells, answer];
}
export function new_game(level, seed) {
  let data, offset, selected;
  data = puzzle(level, seed);
  selected = 40;
  for (offset=0; offset<41; offset++) {
    if ((!data[0][(40 - offset)])) {
      selected = (40 - offset);
      break;
    }
    if ((!data[0][(40 + offset)])) {
      selected = (40 + offset);
      break;
    }
  }
  return {"level": level, "seed": seed, "given": data[0], "answer": data[1], "cells": data[0].slice(), "notes": Array(81).fill(0), "selected": selected, "history": [], "mistakes": 0, "hints": 0, "won": false};
}
export function remember(game, index) {
  game["history"].push([game["cells"].slice(), game["notes"].slice(), index]);
  if ((game["history"].length > 128)) {
    game["history"].shift();
  }
}
export function undo(game) {
  let past;
  if (((game["history"].length === 0) || game["won"])) {
    return false;
  }
  past = game["history"].pop();
  game["cells"] = past[0];
  game["notes"] = past[1];
  game["selected"] = past[2];
  return true;
}
export function play(game, index, digit, pencil) {
  let cells, done, i, notes;
  if ((game["won"] || (index < 0) || (index > 80) || (digit < 0) || (digit > 9))) {
    return "blocked";
  }
  game["selected"] = index;
  if (game["given"][index]) {
    return "given";
  }
  cells = game["cells"];
  notes = game["notes"];
  if ((pencil && digit)) {
    if (cells[index]) {
      return "occupied";
    }
    remember(game, index);
    notes[index] ^= (1 << digit);
    return "note";
  }
  if (((cells[index] === digit) && (notes[index] === 0))) {
    return "same";
  }
  remember(game, index);
  cells[index] = digit;
  notes[index] = 0;
  if ((digit === 0)) {
    return "erased";
  }
  if ((digit !== game["answer"][index])) {
    game["mistakes"] += 1;
    return "mistake";
  }
  done = true;
  for (i=0; i<81; i++) {
    if (related(index, i)) {
      notes[i] &= (~(1 << digit));
    }
    if ((cells[i] !== game["answer"][i])) {
      done = false;
    }
  }
  game["won"] = done;
  if (done) {
    return "won";
  }
  return "correct";
}
export function hint(game) {
  let i, step;
  for (step=0; step<81; step++) {
    i = ((game["selected"] + step) % 81);
    if ((game["cells"][i] !== game["answer"][i])) {
      game["hints"] += 1;
      return play(game, i, game["answer"][i], false);
    }
  }
  return "blocked";
}
