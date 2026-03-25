class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.contacts = []   # store full contact names


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, name: str):
        node = self.root
        for char in name.lower():
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.contacts.append(name)

    def search_prefix(self, prefix: str):
        node = self.root
        for char in prefix.lower():
            if char not in node.children:
                return []
            node = node.children[char]
        return self._collect_contacts(node)

    def _collect_contacts(self, node):
        result = []
        if node.is_end:
            result.extend(node.contacts)
        for child in node.children.values():
            result.extend(self._collect_contacts(child))
        return result