package pov

type Tree struct {
	value    string
	children []*Tree
}

// New creates and returns a new Tree with the given root value and children.
func New(value string, children ...*Tree) *Tree {
	return &Tree{
		value:    value,
		children: children,
	}
}

// Value returns the value at the root of a tree.
func (tr *Tree) Value() string {
	if tr == nil {
		return ""
	}
	return tr.value
}

// Children returns a slice containing the children of a tree.
// There is no need to sort the elements in the result slice,
// they can be in any order.
func (tr *Tree) Children() []*Tree {
	if tr == nil {
		return nil
	}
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

// POV problem-specific functions

// FromPov returns the pov from the node specified in the argument.
func (tr *Tree) FromPov(from string) *Tree {
	if tr == nil {
		return nil
	}
	path := tr.findPath(from)
	if path == nil {
		return nil
	}
	return tr.buildTreeFromPath(path)
}

// PathTo returns the shortest path between two nodes in the tree.
func (tr *Tree) PathTo(from, to string) []string {
	if tr == nil {
		return nil
	}
	pathFrom := tr.findPath(from)
	if pathFrom == nil {
		return nil
	}
	pathTo := tr.findPath(to)
	if pathTo == nil {
		return nil
	}

	i := 0
	for i < len(pathFrom) && i < len(pathTo) && pathFrom[i] == pathTo[i] {
		i++
	}
	var result []string
	for j := len(pathFrom) - 1; j >= i; j-- {
		result = append(result, pathFrom[j])
	}
	for j := i; j < len(pathTo); j++ {
		result = append(result, pathTo[j])
	}
	return result
}

// findPath finds the path from root to node with value 'value'
func (tr *Tree) findPath(value string) []string {
	if tr == nil {
		return nil
	}
	if tr.value == value {
		return []string{tr.value}
	}
	for _, child := range tr.children {
		if path := child.findPath(value); path != nil {
			return append([]string{tr.value}, path...)
		}
	}
	return nil
}

// buildTreeFromPath builds a tree from a path slice (e.g. ["a", "b", "c"] means a->b->c)
func (tr *Tree) buildTreeFromPath(path []string) *Tree {
	if len(path) == 0 {
		return nil
	}
	if len(path) == 1 {
		return New(path[0])
	}
	childTree := tr.buildTreeFromPath(path[1:])
	return New(path[0], childTree)
}
