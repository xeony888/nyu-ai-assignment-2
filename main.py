from dpll import DPLLTop
from dataclasses import dataclass, field


@dataclass
class Node:
    name: str
    treasures: list[str] = field(default_factory=list)
    neighbors: list[str] = field(default_factory=list)

def parse(lines: list[str]) -> tuple[list[Node], list[str], int]:
    nodes: dict[str, Node] = {}
    treasures: list[str] = []
    max_len: int = int(lines[2].strip())
    for item in lines[0].split(" "):
        key = item.strip()
        if not key:
            continue
        nodes[key] = Node(name=key)
    for item in lines[1].split(" "):
        treasure = item.strip()
        if not treasure:
            continue
        treasures.append(treasure)
    for i in range(3, len(lines)):
        line = lines[i].strip()
        if not line:
            continue
        components = line.split()
        name = components[0].strip()
        node = nodes[name]
        current = ""
        for ii in range(1, len(components)):
            value = components[ii].strip()
            if not value:
                continue
            elif value == "TREASURES":
                current = "TREASURES"
            elif value == "NEXT":
                current = "NEXT"
            else:
                if current == "TREASURES":
                    node.treasures.append(value)
                elif current == "NEXT":
                    node.neighbors.append(value)
    return ([v for v in nodes.values()], treasures, max_len)

def generate_atoms(nodes: list[Node], treasures: list[str], max_len: int) -> tuple[list[str], list[str]]:
    at_clauses: list[str] = []
    has_clauses: list[str] = []
    node_names = [node.name for node in nodes]
    for time in range(max_len + 1):
        for node_name in node_names:
            at_clauses.append(f"At({node_name},{time})")
    for time in range(max_len + 1):
        for treasure in treasures:
            has_clauses.append(f"Has({treasure},{time})")
    
    return at_clauses, has_clauses
def find_index(atom: str) -> int:
    return int(atom.removeprefix("At(").removeprefix("Has(").removesuffix(")").strip().split(",")[1])
def find_letter(atom: str) -> str:
    return atom.removeprefix("At(").removeprefix("Has(").strip().split(",")[0]
def generate_clauses(at_atoms: list[str], has_atoms: list[str], nodes: list[Node], max_index: int, treasures: list[str]) -> tuple[list[set[int]], dict[int,str]]:
    index = 1
    clause_map: dict[str, int] = {}
    atoms: list[set[int]] = []
    for atom in at_atoms:
        clause_map[atom] = index
        index += 1
    for atom in has_atoms:
        clause_map[atom] = index
        index += 1
    
    # category 1
    for i in range(max_index + 1):
        for a in range(len(nodes)):
            for b in range(a + 1, len(nodes)):   # <-- avoids (B,A) after (A,B)
                n1, n2 = nodes[a], nodes[b]
                at_one = f"At({n1.name},{i})"
                at_two = f"At({n2.name},{i})"
                s = {-clause_map[at_one], -clause_map[at_two]}
                atoms.append(s)

    # category 2
    for index in range(max_index):
        for node in nodes:
            at_one = f"At({node.name},{index})"
            result = [-1 * clause_map[at_one]]
            for other in node.neighbors:
                at_two = f"At({other},{index+1})"
                result.append(clause_map[at_two])
            atoms.append(set(result))

    # category 3
    for node in nodes:
        for treasure in node.treasures:
            for i in range(max_index + 1):
                at_atom = f"At({node.name},{i})"
                has_atom = f"Has({treasure},{i})"
                atoms.append({-1 * clause_map[at_atom], clause_map[has_atom]})

    # category 4
    for treasure in treasures:
        for i in range(max_index):
            has_one = f"Has({treasure},{i})"
            has_two = f"Has({treasure},{i+1})"
            atoms.append({-1 * clause_map[has_one], clause_map[has_two]})
    
    # category 5
    for treasure in treasures:
        providers = [n for n in nodes if treasure in n.treasures]
        for i in range(1, max_index + 1):  # i = 1..K
            clause = {
                clause_map[f"Has({treasure},{i-1})"],    # Has(T, i-1)
                -clause_map[f"Has({treasure},{i})"],     # ¬Has(T, i)
            }
            for n in providers:
                clause.add(clause_map[f"At({n.name},{i})"])  # At(Mk, i)
            atoms.append(clause)
    
    # category 6
    start_atom = "At(START,0)"
    atoms.append({clause_map[start_atom]})

    # category 7
    for treasure in treasures:
        has_atom = f"Has({treasure},0)"
        atoms.append({-1 * clause_map[has_atom]})

    # category 8
    for treasure in treasures:
        has_atom = f"Has({treasure},{max_index})"
        atoms.append({clause_map[has_atom]})

    reversed_clause_map = {v: k for k,v in clause_map.items()}
    return atoms, reversed_clause_map
def print_clauses(clauses: list[set[int]], clause_map: dict[int, str]):
    for clause in clauses:
        str = ""
        for item in clause:
            if item < 0:
                str += "~"
            str += clause_map[abs(item)]
            str += " "
        print(str)
def main():
    with open("input.txt", "r") as f:
        content = f.read()
        lines = content.split("\n")
        nodes, treasures, max_len = parse(lines)
        at_atoms, has_atoms = generate_atoms(nodes, treasures, max_len)
        clauses, clause_map = generate_clauses(at_atoms, has_atoms, nodes, max_len, treasures)
        solvable, states = DPLLTop(clauses)
        print(solvable, states)
        if not solvable:
            print("Problem not solvable")
        else:
            true_clauses: list[str] = []
            for i in range(len(states)):
                index = states[i]
                if index == 1:
                    name = clause_map.get(i)
                    if name is not None:
                        true_clauses.append(name)
            true_at_clauses = [clause for clause in true_clauses if clause.startswith("At(")]
            true_at_clauses = sorted(true_at_clauses, key=find_index)
            result = " ".join([find_letter(clause) for clause in true_at_clauses])
            print(result)

if __name__ == "__main__":
    main()