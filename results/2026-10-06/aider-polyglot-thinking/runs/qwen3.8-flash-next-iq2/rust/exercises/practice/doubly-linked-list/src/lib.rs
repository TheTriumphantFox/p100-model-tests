// this module adds some functionality based on the required implementations
// here like: `LinkedList::pop_back` or `Clone for LinkedList<T>`
// You are free to use anything in it, but it's mainly for the test framework.
mod pre_implemented;

use std::marker::PhantomData;
use std::ptr::NonNull;

struct Node<T> {
    data: T,
    next: Option<NonNull<Node<T>>>,
    prev: Option<NonNull<Node<T>>>,
}

pub struct LinkedList<T> {
    head: Option<NonNull<Node<T>>>,
    tail: Option<NonNull<Node<T>>>,
    len: usize,
    marker: PhantomData<T>,
}

pub struct Cursor<'a, T> {
    current: Option<NonNull<Node<T>>>,
    marker: PhantomData<&'a mut T>,
}

pub struct Iter<'a, T> {
    current: Option<NonNull<Node<T>>>,
    marker: PhantomData<&'a T>,
}

impl<T> LinkedList<T> {
    pub fn new() -> Self {
        LinkedList {
            head: None,
            tail: None,
            len: 0,
            marker: PhantomData,
        }
    }

    // You may be wondering why it's necessary to have is_empty()
    // when it can easily be determined from len().
    // It's good custom to have both because len() can be expensive for some types,
    // whereas is_empty() is almost always cheap.
    // (Also ask yourself whether len() is expensive for LinkedList)
    pub fn is_empty(&self) -> bool {
        self.len == 0
    }

    pub fn len(&self) -> usize {
        self.len
    }

    /// Return a cursor positioned on the front element
    pub fn cursor_front(&mut self) -> Cursor<'_, T> {
        Cursor {
            current: self.head,
            marker: PhantomData,
        }
    }

    /// Return a cursor positioned on the back element
    pub fn cursor_back(&mut self) -> Cursor<'_, T> {
        Cursor {
            current: self.tail,
            marker: PhantomData,
        }
    }

    /// Return an iterator that moves from front to back
    pub fn iter(&self) -> Iter<'_, T> {
        Iter {
            current: self.head,
            marker: PhantomData,
        }
    }
}

// the cursor is expected to act as if it is at the position of an element
// and it also has to work with and be able to insert into an empty list.
impl<T> Cursor<'_, T> {
    /// Take a mutable reference to the current element
    pub fn peek_mut(&mut self) -> Option<&mut T> {
        self.current.map(|node| unsafe { &mut (*node.as_ptr()).data })
    }

    /// Move one position forward (towards the back) and
    /// return a reference to the new position
    #[allow(clippy::should_implement_trait)]
    pub fn next(&mut self) -> Option<&mut T> {
        let next = match self.current {
            Some(node) => unsafe { (*node.as_ptr()).next },
            None => None,
        };
        self.current = next;
        self.current.map(|node| unsafe { &mut (*node.as_ptr()).data })
    }

    /// Move one position backward (towards the front) and
    /// return a reference to the new position
    pub fn prev(&mut self) -> Option<&mut T> {
        let prev = match self.current {
            Some(node) => unsafe { (*node.as_ptr()).prev },
            None => None,
        };
        self.current = prev;
        self.current.map(|node| unsafe { &mut (*node.as_ptr()).data })
    }

    /// Remove and return the element at the current position and move the cursor
    /// to the neighboring element that's closest to the back. This can be
    /// either the next or previous position.
    pub fn take(&mut self) -> Option<T> {
        let current = self.current?;
        unsafe {
            let node = current.as_ptr();
            let next = (*node).next;
            let prev = (*node).prev;

            // Update neighbors' pointers
            if let Some(next_node) = next {
                (*next_node.as_ptr()).prev = prev;
            }
            if let Some(prev_node) = prev {
                (*prev_node.as_ptr()).next = next;
            }

            // Move cursor to the next element (closest to back), or prev if no next
            self.current = next.or(prev);

            // Read the data out of the node using ptr::read to move it out
            let data = std::ptr::read(&(*node).data);
            // Now dealloc the node's memory. Since data was moved out via ptr::read,
            // we must prevent its drop. We simply dealloc without dropping fields.
            let layout = std::alloc::Layout::new::<Node<T>>();
            std::alloc::dealloc(node as *mut u8, layout);
            Some(data)
        }
    }

    /// Insert an element just before the current position and move the cursor
    /// to the new element. If the cursor is at the end of the list, the new
    /// element is inserted at the back.
    pub fn insert_before(&mut self, element: T) -> &mut T {
        unsafe {
            let new_node = Box::into_raw(Box::new(Node {
                data: element,
                next: self.current,
                prev: None,
            }));

            if let Some(current) = self.current {
                (*current.as_ptr()).prev = NonNull::new(new_node);
            }
            self.current = NonNull::new(new_node);

            Some(&mut (*self.current.unwrap().as_ptr()).data)
        }
    }

    /// Insert an element just after the current position and move the cursor
    /// to the new element. If the cursor is at the end of the list, the new
    /// element is inserted at the back.
    pub fn insert_after(&mut self, element: T) -> &mut T {
        unsafe {
            let new_node = Box::into_raw(Box::new(Node {
                data: element,
                next: None,
                prev: self.current,
            }));

            if let Some(current) = self.current {
                let current_next = (*current.as_ptr()).next;
                (*new_node).next = current_next;
                (*current.as_ptr()).next = NonNull::new(new_node);
                if let Some(next_node) = current_next {
                    (*next_node.as_ptr()).prev = NonNull::new(new_node);
                }
            }

            self.current = NonNull::new(new_node);

            Some(&mut (*self.current.unwrap().as_ptr()).data)
        }
    }
}

impl<'a, T> Iterator for Iter<'a, T> {
    type Item = &'a T;

    fn next(&mut self) -> Option<&'a T> {
        let current = self.current?;
        unsafe {
            let node = current.as_ptr();
            let next = (*node).next;
            self.current = next;
            Some(&(*node).data)
        }
    }
}

impl<T> Drop for LinkedList<T> {
    fn drop(&mut self) {
        let mut current = self.head;
        while let Some(node) = current {
            unsafe {
                let node = node.as_ptr();
                let next = (*node).next;
                // Drop the node's memory
                drop(Box::from_raw(node));
                current = next;
            }
        }
    }
}

// Safety: LinkedList is Send and Sync if T is Send/Sync,
// since it only contains raw pointers to nodes owned by the list.
unsafe impl<T: Send> Send for LinkedList<T> {}
unsafe impl<T: Sync> Sync for LinkedList<T> {}
