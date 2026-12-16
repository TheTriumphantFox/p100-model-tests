export class Zipper {
  constructor(focus, trail) {
    this._focus = focus;
    this._trail = trail;
  }

  static fromTree(tree) {
    return new Zipper(tree, []);
  }

  toTree() {
    let node = this._focus;
    for (let i = this._trail.length - 1; i >= 0; i--) {
      const { dir, value, sibling } = this._trail[i];
      if (dir === 'left') {
        node = { value, left: node, right: sibling };
      } else {
        node = { value, left: sibling, right: node };
      }
    }
    return node;
  }

  value() {
    return this._focus.value;
  }

  left() {
    if (this._focus.left === null) return null;
    return new Zipper(
      this._focus.left,
      [...this._trail, { dir: 'left', value: this._focus.value, sibling: this._focus.right }]
    );
  }

  right() {
    if (this._focus.right === null) return null;
    return new Zipper(
      this._focus.right,
      [...this._trail, { dir: 'right', value: this._focus.value, sibling: this._focus.left }]
    );
  }

  up() {
    if (this._trail.length === 0) return null;
    const last = this._trail[this._trail.length - 1];
    const newTrail = this._trail.slice(0, -1);
    let newFocus;
    if (last.dir === 'left') {
      newFocus = { value: last.value, left: this._focus, right: last.sibling };
    } else {
      newFocus = { value: last.value, left: last.sibling, right: this._focus };
    }
    return new Zipper(newFocus, newTrail);
  }

  setValue(val) {
    return new Zipper(
      { ...this._focus, value: val },
      this._trail
    );
  }

  setLeft(tree) {
    return new Zipper(
      { ...this._focus, left: tree },
      this._trail
    );
  }

  setRight(tree) {
    return new Zipper(
      { ...this._focus, right: tree },
      this._trail
    );
  }
}
