package pov

type Tree struct {
	value    string
	children []*Tree
}

// New creates and returns a new Tree with the given root value and children.
func New(value string, children ...*Tree) *Tree {
	return &Tree{value: value, children: children}
}

// Value returns the value at the root of a tree.
func (tr *Tree) Value() string {
	return tr.value
}

// Children returns a slice containing the children of a tree.
// There is no need to sort the elements in the result slice,
// they can be in any order.
func (tr *Tree) Children() []*Tree {
	return tr.children
}

// String describes a tree in a compact S-expression format.
// This helps to make test outputs more readable.
// Feel free to adapt this method as you see fit.
func (tr *Tree) String() string {
	if tr == nil {
		return "nil"
	}
	result := tr.Value()
	if len(tr.Children()) == 0 {
		return result
	}
	for _, ch := range tr.Children() {
		result += " " + ch.String()
	}
	return "(" + result + ")"
}

// findPath returns the path (slice of *Tree) from the root of tr to the node
// with the given value, or nil if not found.
func findPath(tr *Tree, value string) []*Tree {
	if tr == nil {
		return nil
	}
	if tr.value == value {
		return []*Tree{tr}
	}
	for _, child := range tr.children {
		path := findPath(child, value)
		if path != nil {
			return append([]*Tree{tr}, path...)
		}
	}
	return nil
}

// FromPov returns the pov from the node specified in the argument.
func (tr *Tree) FromPov(from string) *Tree {
	path := findPath(tr, from)
	if path == nil {
		return nil
	}

	n := len(path)
	if n == 1 {
		return tr
	}

	// Rebuild the tree by walking the path from root to target.
	// Each node keeps its non-path children and gains the reoriented
	// previous node (its former parent) as a new child.
	var prev *Tree
	for i := 0; i < n; i++ {
		var newChildren []*Tree
		for _, c := range path[i].children {
			if i+1 < n && c == path[i+1] {
				continue
			}
			newChildren = append(newChildren, c)
		}
		if prev != nil {
			newChildren = append(newChildren, prev)
		}
		prev = &Tree{value: path[i].value, children: newChildren}
	}

	return prev
}

// PathTo returns the shortest path between two nodes in the tree.
func (tr *Tree) PathTo(from, to string) []string {
	reoriented := tr.FromPov(from)
	if reoriented == nil {
		return nil
	}

	path := findPath(reoriented, to)
	if path == nil {
		return nil
	}

	result := make([]string, len(path))
	for i, node := range path {
		result[i] = node.value
	}
	return result
}
