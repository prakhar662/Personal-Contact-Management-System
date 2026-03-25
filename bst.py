class BSTNode:
    def __init__(self, name, contact):
        self.name = name
        self.contact = contact
        self.left = None
        self.right = None


class ContactBST:
    def __init__(self):
        self.root = None

    def insert(self, name, contact):
        if self.root is None:
            self.root = BSTNode(name, contact)
        else:
            self._insert(self.root, name, contact)

    def _insert(self, node, name, contact):
        if name.lower() < node.name.lower():
            if node.left is None:
                node.left = BSTNode(name, contact)
            else:
                self._insert(node.left, name, contact)
        else:
            if node.right is None:
                node.right = BSTNode(name, contact)
            else:
                self._insert(node.right, name, contact)

    def inorder(self):
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append((node.name, node.contact))
            self._inorder(node.right, result)