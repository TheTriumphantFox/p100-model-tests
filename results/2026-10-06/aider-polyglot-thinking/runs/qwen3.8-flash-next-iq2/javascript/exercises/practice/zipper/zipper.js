export class Zipper {
  constructor(node, trail) {
    this._focus = node;
    this._trail = trail || [];
  }

  static fromTree(tree) {
    return new Zipper(tree, []);
  }

  toTree() {
    let tree = this._focus;
    for (let i = this._trail.length - 1; i >= 0; i--) {
      const breadcrumb = this._trail[i];
      if (breadcrumb.dir === 'l') {
        tree = { value: breadcrumb.value, left: tree, right: breadcrumb.right };
      } else {
        tree = { value: breadcrumb.value, left: breadcrumb.left, right: tree };
      }
    }
    return tree;
  }

  value() {
    return this._focus.value;
  }

  left() {
    if (this._focus.left === null || this._focus.left === undefined) {
      return null;
    }
    const breadcrumb = { value: this._focus.value, left: null, right: this._focus.right, dir: 'l' };
    return new Zipper(this._focus.left, [...this._trail, breadcrumb]);
  }

  right() {
    if (this._focus.right === null || this._focus.right === undefined) {
      return null;
    }
    const breadcrumb = { value: this._focus.value, left: this._focus.left, right: null, dir: 'r' };
    return new Zipper(this._focus.right, [...this._trail, breadcrumb]);
  }

  up() {
    if (this._trail.length === 0) {
      return null;
    }
    const trail = [...this._trail];
    const breadcrumb = trail.pop();
    let node;
    if (breadcrumb.dir === 'l') {
      node = { value: breadcrumb.value, left: this._focus, right: breadcrumb.right };
    } else {
      node = { value: breadcrumb.value, left: breadcrumb.left, right: this._focus };
    }
    return new Zipper(node, trail);
  }

  setValue(val) {
    const node = { value: val, left: this._focus.left, right: this._focus.right };
    return new Zipper(node, [...this._trail]);
  }

  setLeft(node) {
    const newNode = { value: this._focus.value, left: node, right: this._focus.right };
    return new Zipper(newNode, [...this._trail]);
  }

  setRight(node) {
    const newNode = { value: this._focus.value, left: this._focus.left, right: node };
    return new Zipper(newNode, [...this._trail]);
  }
}
