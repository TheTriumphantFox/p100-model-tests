mod pre_implemented;

use std::alloc::{dealloc, Layout};
use std::marker::PhantomData;
use std::ptr;

/// A node in the doubly linked list.
///
/// # Safety Invariants
/// - `next` is either null or points to a valid `Node<T>` allocated with `Box::into_raw`.
/// - `prev` is either null or points to a valid `Node<T>` allocated with `Box::into_raw`.
/// - A node is either part of a list (reachable from head/tail) or not referenced at all.
struct Node<T> {
    data: T,
    next: *mut Node<T>,
    prev: *mut Node<T>,
}

/// A doubly linked list.
///
/// # Safety Invariants
/// - `head` is either null (empty list) or a valid pointer to the first `Node<T>`.
/// - `tail` is either null (empty list) or a valid pointer to the last `Node<T>`.
/// - `len` accurately reflects the number of nodes in the list.
/// - All nodes form a single contiguous doubly-linked chain from head to tail.
/// - For an empty list, both `head` and `tail` are null and `len` is 0.
///
/// # Variance
/// This struct is covariant over `T`. The raw pointers are stored as `*mut ()`
/// to avoid invariance, and `PhantomData<T>` provides the covariant type parameter.
pub struct LinkedList<T> {
    head: *mut (),
    tail: *mut (),
    len: usize,
    _marker: PhantomData<T>,
}

/// A cursor that provides mutable access to a position in the list.
///
/// # Safety Invariants
/// - `current` is either null (empty list or positioned past an end) or a valid
///   pointer to a `Node<T>` that is part of `list`.
/// - The cursor holds the unique `&mut` borrow on the list, so no other references
///   to the list's nodes can exist simultaneously.
pub struct Cursor<'a, T> {
    list: &'a mut LinkedList<T>,
    current: *mut (),
}

/// An iterator over the elements of a `LinkedList`, from front to back.
///
/// # Safety Invariants
/// - `current` is either null (iteration complete) or a valid pointer to a `Node<T>`
///   that is part of the list being iterated.
/// - The iterator holds a shared reference to the list, guaranteeing no mutation
///   occurs during iteration.
pub struct Iter<'a, T> {
    current: *const (),
    _marker: PhantomData<&'a T>,
}

impl<T> LinkedList<T> {
    pub fn new() -> Self {
        LinkedList {
            head: ptr::null_mut(),
            tail: ptr::null_mut(),
            len: 0,
            _marker: PhantomData,
        }
    }

    pub fn is_empty(&self) -> bool {
        self.len == 0
    }

    pub fn len(&self) -> usize {
        self.len
    }

    /// Return a cursor positioned on the front element.
    /// If the list is empty, the cursor is positioned at null.
    pub fn cursor_front(&mut self) -> Cursor<'_, T> {
        let current = self.head;
        Cursor {
            list: self,
            current,
        }
    }

    /// Return a cursor positioned on the back element.
    /// If the list is empty, the cursor is positioned at null.
    pub fn cursor_back(&mut self) -> Cursor<'_, T> {
        let current = self.tail;
        Cursor {
            list: self,
            current,
        }
    }

    /// Return an iterator that moves from front to back.
    pub fn iter(&self) -> Iter<'_, T> {
        Iter {
            current: self.head as *const (),
            _marker: PhantomData,
        }
    }
}

impl<T> Cursor<'_, T> {
    /// Take a mutable reference to the current element.
    /// Returns `None` if the cursor is positioned at null (empty list).
    pub fn peek_mut(&mut self) -> Option<&mut T> {
        if self.current.is_null() {
            return None;
        }
        // Safety: `current` is a valid pointer to a node in the list (invariant).
        // We hold `&mut` on the list, so no other references to this node exist.
        let node = unsafe { &mut *(self.current as *mut Node<T>) };
        Some(&mut node.data)
    }

    /// Move one position forward (towards the back) and
    /// return a reference to the new position.
    #[allow(clippy::should_implement_trait)]
    pub fn next(&mut self) -> Option<&mut T> {
        if self.current.is_null() {
            return None;
        }
        // Safety: `current` is a valid node pointer; its `next` field is either
        // null or a valid node pointer (invariant).
        unsafe {
            let node = &*(self.current as *const Node<T>);
            self.current = node.next as *mut ();
        }
        self.peek_mut()
    }

    /// Move one position backward (towards the front) and
    /// return a reference to the new position.
    pub fn prev(&mut self) -> Option<&mut T> {
        if self.current.is_null() {
            return None;
        }
        // Safety: `current` is a valid node pointer; its `prev` field is either
        // null or a valid node pointer (invariant).
        unsafe {
            let node = &*(self.current as *const Node<T>);
            self.current = node.prev as *mut ();
        }
        self.peek_mut()
    }

    /// Remove and return the element at the current position and move the cursor
    /// to the neighboring element that's closest to the back.
    pub fn take(&mut self) -> Option<T> {
        if self.current.is_null() {
            return None;
        }

        let current = self.current as *mut Node<T>;

        // Safety: `current` is a valid node pointer (invariant).
        // We hold exclusive access via `&mut` on the list.
        unsafe {
            let prev = (*current).prev;
            let next = (*current).next;

            // Move cursor to the neighbor closest to the back:
            // prefer `next` (towards back), fall back to `prev`.
            self.current = if !next.is_null() {
                next as *mut ()
            } else {
                prev as *mut ()
            };

            // Unlink the node from the list.
            if !prev.is_null() {
                (*prev).next = next;
            } else {
                self.list.head = next as *mut ();
            }
            if !next.is_null() {
                (*next).prev = prev;
            } else {
                self.list.tail = prev as *mut ();
            }

            self.list.len -= 1;

            // Read the data out of the node (moves it).
            let data = ptr::read(&(*current).data);

            // Deallocate the node. We already moved the data out via `ptr::read`,
            // so we must NOT drop the node (that would double-drop the data).
            // We only free the raw memory allocation.
            dealloc(
                current as *mut u8,
                Layout::new::<Node<T>>(),
            );

            Some(data)
        }
    }

    /// Insert an element after the current position.
    /// If the list is empty (current is null), the element becomes the only node.
    pub fn insert_after(&mut self, element: T) {
        let new_node: *mut Node<T> = Box::into_raw(Box::new(Node {
            data: element,
            next: ptr::null_mut(),
            prev: ptr::null_mut(),
        }));

        // Safety: We hold `&mut` on the list, so we have exclusive access.
        // `new_node` is a freshly allocated, valid node.
        unsafe {
            if self.current.is_null() {
                // Empty list: new node becomes both head and tail.
                self.list.head = new_node as *mut ();
                self.list.tail = new_node as *mut ();
                self.current = new_node as *mut ();
            } else {
                let current = self.current as *mut Node<T>;
                let next = (*current).next;

                (*current).next = new_node;
                (*new_node).prev = current;
                (*new_node).next = next;

                if !next.is_null() {
                    (*next).prev = new_node;
                } else {
                    self.list.tail = new_node as *mut ();
                }
                // Cursor stays at its current position.
            }
            self.list.len += 1;
        }
    }

    /// Insert an element before the current position.
    /// If the list is empty (current is null), the element becomes the only node.
    pub fn insert_before(&mut self, element: T) {
        let new_node: *mut Node<T> = Box::into_raw(Box::new(Node {
            data: element,
            next: ptr::null_mut(),
            prev: ptr::null_mut(),
        }));

        // Safety: We hold `&mut` on the list, so we have exclusive access.
        // `new_node` is a freshly allocated, valid node.
        unsafe {
            if self.current.is_null() {
                // Empty list: new node becomes both head and tail.
                self.list.head = new_node as *mut ();
                self.list.tail = new_node as *mut ();
                self.current = new_node as *mut ();
            } else {
                let current = self.current as *mut Node<T>;
                let prev = (*current).prev;

                (*current).prev = new_node;
                (*new_node).next = current;
                (*new_node).prev = prev;

                if !prev.is_null() {
                    (*prev).next = new_node;
                } else {
                    self.list.head = new_node as *mut ();
                }
                // Cursor stays at its current position.
            }
            self.list.len += 1;
        }
    }
}

impl<'a, T> Iterator for Iter<'a, T> {
    type Item = &'a T;

    fn next(&mut self) -> Option<&'a T> {
        if self.current.is_null() {
            return None;
        }
        // Safety: `current` is a valid pointer to a node in the list (invariant).
        // We hold a shared reference (`&'a`) to the list, so the node's memory
        // is guaranteed to be valid for lifetime `'a` and no mutation can occur.
        let node = unsafe { &*(self.current as *const Node<T>) };
        let data: &'a T = &node.data;
        self.current = node.next as *const ();
        Some(data)
    }
}

impl<T> Drop for LinkedList<T> {
    fn drop(&mut self) {
        // Walk the list from head to tail, freeing each node.
        // Safety: `head` is either null or a valid node pointer (invariant).
        // Each node's `next` is either null or a valid node pointer (invariant).
        // We hold `&mut self`, so no other references exist.
        unsafe {
            let mut current = self.head as *mut Node<T>;
            while !current.is_null() {
                let next = (*current).next;
                // Drop the node (which drops the contained data) and free memory.
                drop(Box::from_raw(current));
                current = next;
            }
        }
        self.head = ptr::null_mut();
        self.tail = ptr::null_mut();
        self.len = 0;
    }
}

// Safety: `LinkedList<T>` is `Send` if `T` is `Send`.
// The raw pointers inside always point to valid `Node<T>` allocations,
// and ownership of the entire list (and thus all nodes) moves with the list.
unsafe impl<T: Send> Send for LinkedList<T> {}

// Safety: `LinkedList<T>` is `Sync` if `T` is `Send + Sync`.
// Shared access to the list only exposes `&self` methods (`len`, `is_empty`, `iter`),
// which do not mutate the list. The raw pointers are only dereferenced in ways
// that respect the shared/mutable borrow rules enforced by the type system.
unsafe impl<T: Send + Sync> Sync for LinkedList<T> {}
