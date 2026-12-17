use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let capacity_line = lines.next().expect("Missing capacity line");
    let capacity: usize = capacity_line.expect("Failed to read capacity line")
        .trim().parse().expect("Capacity must be a number");

    let mut cache = LruCache::new(capacity);
    for line in lines {
        let line = line.expect("Failed to read line");
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "GET" if parts.len() == 2 => {
                let key = parts[1];
                match cache.get(key) {
                    Some(value) => println!("{}", value),
                    None => println!("-1"),
                }
            },
            "PUT" if parts.len() == 3 => {
                let key = parts[1];
                let value = parts[2];
                cache.put(key, value);
            },
            _ => {
                // Invalid command format - ignore as per problem statement
                // (though problem says input is well-formed)
            }
        }
    }
}

struct LruCache<'a> {
    capacity: usize,
    key_to_node: HashMap<&'a str, Node>,
    lru_list: DoublyLinkedList<&'a str>,
}

struct Node {
    key: String,
    value: String,
    prev: *mut Node,
    next: *mut Node,
}

struct DoublyLinkedList<T> {
    head: *mut Node,
    tail: *mut Node,
    _marker: std::marker::PhantomData<T>,
}

impl<'a> LruCache<'a> {
    fn new(capacity: usize) -> Self {
        LruCache {
            capacity,
            key_to_node: HashMap::new(),
            lru_list: DoublyLinkedList::new(),
        }
    }

    fn get(&mut self, key: &'a str) -> Option<&str> {
        if self.capacity == 0 {
            return None;
        }

        if let Some(node) = self.key_to_node.get_mut(key) {
            // Move to front (most recently used)
            self.lru_list.remove_node(node);
            self.lru_list.push_front(node);
            Some(&node.value)
        } else {
            None
        }
    }

    fn put(&mut self, key: &'a str, value: &'a str) {
        if self.capacity == 0 {
            return;
        }

        if let Some(existing) = self.key_to_node.get_mut(key) {
            // Update existing value and move to front
            existing.value = value.to_string();
            self.lru_list.remove_node(existing);
            self.lru_list.push_front(existing);
        } else {
            // Insert new node
            if self.key_to_node.len() >= self.capacity {
                // Evict least recently used
                if let Some(lru_key) = self.lru_list.pop_back() {
                    self.key_to_node.remove(lru_key);
                }
            }

            let node = Node {
                key: key.to_string(),
                value: value.to_string(),
                prev: std::ptr::null_mut(),
                next: std::ptr::null_mut(),
            };
            let node_ptr = Box::into_raw(Box::new(node));
            self.key_to_node.insert(key, unsafe { &*node_ptr });
            self.lru_list.push_front(unsafe { &mut *node_ptr });
        }
    }
}

impl DoublyLinkedList<&str> {
    fn new() -> Self {
        DoublyLinkedList {
            head: std::ptr::null_mut(),
            tail: std::ptr::null_mut(),
            _marker: std::marker::PhantomData,
        }
    }

    fn push_front(&mut self, node: &mut Node) {
        unsafe {
            node.next = self.head;
            node.prev = std::ptr::null_mut();

            if !self.head.is_null() {
                (*self.head).prev = node as *mut Node;
            } else {
                self.tail = node as *mut Node;
            }

            self.head = node as *mut Node;
        }
    }

    fn remove_node(&mut self, node: &mut Node) {
        unsafe {
            if !node.prev.is_null() {
                (*node.prev).next = node.next;
            } else {
                self.head = node.next;
            }

            if !node.next.is_null() {
                (*node.next).prev = node.prev;
            } else {
                self.tail = node.prev;
            }

            node.prev = std::ptr::null_mut();
            node.next = std::ptr::null_mut();
        }
    }

    fn pop_back(&mut self) -> Option<&str> {
        unsafe {
            if self.tail.is_null() {
                return None;
            }

            let tail_node = &mut *self.tail;
            let key = tail_node.key.as_str();

            if let Some(prev) = tail_node.prev.as_mut() {
                prev.next = std::ptr::null_mut();
                self.tail = prev as *mut Node;
            } else {
                self.head = std::ptr::null_mut();
                self.tail = std::ptr::null_mut();
            }

            tail_node.prev = std::ptr::null_mut();
            tail_node.next = std::ptr::null_mut();

            Some(key)
        }
    }
}

impl Drop for DoublyLinkedList<&str> {
    fn drop(&mut self) {
        while !self.head.is_null() {
            unsafe {
                let node = Box::from_raw(self.head);
                self.head = node.next;
            }
        }
    }
}
