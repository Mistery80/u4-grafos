# grafo_u4.py
# Unidad 4 - Grafos
# Implementación simple de un grafo con matriz y lista de adyacencia.
# Autor: Luis
# Nota: Mantiene ambas representaciones sincronizadas.

from typing import Dict, List, Set, Iterable, Tuple, Optional


class Grafo:
    def __init__(self, dirigido: bool = False) -> None:
        self.dirigido = dirigido
        self._vertices: List[str] = []
        self._index: Dict[str, int] = {}
        self._mat: List[List[int]] = []            # Matriz de adyacencia (0/1)
        self._list: Dict[str, Set[str]] = {}       # Lista de adyacencia

    # ----------------- Operaciones básicas -----------------

    def agregar_vertice(self, etiqueta: str) -> None:
        if etiqueta in self._index:
            return
        self._index[etiqueta] = len(self._vertices)
        self._vertices.append(etiqueta)
        # expandir matriz
        for fila in self._mat:
            fila.append(0)
        self._mat.append([0] * len(self._vertices))
        # expandir lista
        self._list[etiqueta] = set()

    def eliminar_vertice(self, etiqueta: str) -> None:
        if etiqueta not in self._index:
            return
        i = self._index.pop(etiqueta)
        self._vertices.pop(i)
        # quitar fila y columna i
        self._mat.pop(i)
        for fila in self._mat:
            fila.pop(i)
        # reconstruir índices
        self._index = {v: idx for idx, v in enumerate(self._vertices)}
        # actualizar lista
        self._list.pop(etiqueta, None)
        for v in list(self._list.keys()):
            self._list[v].discard(etiqueta)

    def agregar_arista(self, u: str, v: str) -> None:
        if u not in self._index:
            self.agregar_vertice(u)
        if v not in self._index:
            self.agregar_vertice(v)
        iu, iv = self._index[u], self._index[v]
        self._mat[iu][iv] = 1
        self._list[u].add(v)
        if not self.dirigido:
            self._mat[iv][iu] = 1
            self._list[v].add(u)

    def eliminar_arista(self, u: str, v: str) -> None:
        if u not in self._index or v not in self._index:
            return
        iu, iv = self._index[u], self._index[v]
        self._mat[iu][iv] = 0
        self._list.get(u, set()).discard(v)
        if not self.dirigido:
            self._mat[iv][iu] = 0
            self._list.get(v, set()).discard(u)

    def existe_arista(self, u: str, v: str) -> bool:
        if u not in self._index or v not in self._index:
            return False
        return self._mat[self._index[u]][self._index[v]] == 1

    def vecinos(self, u: str) -> List[str]:
        return sorted(self._list.get(u, set()))

    def num_vertices(self) -> int:
        return len(self._vertices)

    def num_aristas(self) -> int:
        # Para no dirigido, contamos cada arista una vez
        total = 0
        for i in range(len(self._mat)):
            for j in range(len(self._mat)):
                total += self._mat[i][j]
        return total if self.dirigido else total // 2

    # ----------------- Getters / Setters -----------------

    # Matriz de adyacencia
    def get_matriz_adyacencia(self) -> Tuple[List[str], List[List[int]]]:
        """
        Retorna (orden_vertices, matriz 0/1).
        El orden de los vértices define la correspondencia de índices.
        """
        # retornar copias superficiales para evitar mutación externa accidental
        return list(self._vertices), [fila[:] for fila in self._mat]

    def set_matriz_adyacencia(self, etiquetas: Iterable[str], matriz: List[List[int]]) -> None:
        """
        Establece el grafo a partir de una matriz 0/1 y el orden de etiquetas.
        Debe cumplir: matriz cuadrada y valores 0/1.
        """
        etiquetas = list(etiquetas)
        n = len(etiquetas)
        if any(len(f) != n for f in matriz):
            raise ValueError("La matriz debe ser cuadrada y coincidir con las etiquetas.")
        # validar 0/1
        for f in matriz:
            for x in f:
                if x not in (0, 1):
                    raise ValueError("La matriz sólo admite valores 0/1.")
        # cargar estructura
        self._vertices = etiquetas[:]
        self._index = {v: i for i, v in enumerate(self._vertices)}
        self._mat = [fila[:] for fila in matriz]
        # derivar lista
        self._list = {v: set() for v in self._vertices}
        for i, u in enumerate(self._vertices):
            for j, v in enumerate(self._vertices):
                if self._mat[i][j] == 1:
                    self._list[u].add(v)
        # si es no dirigido, forzar simetría ligera (por si acaso)
        if not self.dirigido:
            for i in range(n):
                for j in range(n):
                    if self._mat[i][j] or self._mat[j][i]:
                        self._mat[i][j] = self._mat[j][i] = 1
                        self._list[self._vertices[i]].add(self._vertices[j])
                        self._list[self._vertices[j]].add(self._vertices[i])

    # Lista de adyacencia
    def get_lista_adyacencia(self) -> Dict[str, List[str]]:
        """Retorna un dict {vertice: [vecinos...]} con listas ordenadas."""
        return {v: sorted(vec) for v, vec in self._list.items()}

    def set_lista_adyacencia(self, lista: Dict[str, Iterable[str]]) -> None:
        """
        Establece el grafo a partir de una lista de adyacencia.
        Acepta iterables como valores (se convierten a set).
        """
        # normalizar
        vertices = sorted(set(lista.keys()) | {w for vs in lista.values() for w in vs})
        self._vertices = vertices
        self._index = {v: i for i, v in enumerate(vertices)}
        self._list = {v: set() for v in vertices}
        for u, vecinos in lista.items():
            u = str(u)
            if u not in self._list:
                self._list[u] = set()
                self._vertices.append(u)
                self._index[u] = len(self._vertices) - 1
            for v in vecinos:
                v = str(v)
                if v not in self._list:
                    self._list[v] = set()
                    self._vertices.append(v)
                    self._index[v] = len(self._vertices) - 1
                self._list[u].add(v)
                if not self.dirigido:
                    self._list[v].add(u)
        # construir matriz
        n = len(self._vertices)
        self._mat = [[0] * n for _ in range(n)]
        for u, vecs in self._list.items():
            iu = self._index[u]
            for v in vecs:
                iv = self._index[v]
                self._mat[iu][iv] = 1

    # ----------------- Utilidades -----------------

    def __str__(self) -> str:
        vs, M = self.get_matriz_adyacencia()
        filas = ["   " + " ".join(f"{v:>3}" for v in vs)]
        for i, vi in enumerate(vs):
            filas.append(f"{vi:>3} " + " ".join(f"{c:>3}" for c in M[i]))
        return "Matriz de adyacencia:\n" + "\n".join(filas) + \
               "\n\nLista de adyacencia:\n" + \
               "\n".join(f"{v}: {sorted(list(self._list[v]))}" for v in vs)


# ----------------- Ejemplo de uso rápido -----------------
if __name__ == "__main__":
    g = Grafo(dirigido=False)
    for v in ("A", "B", "C", "D"):
        g.agregar_vertice(v)
    g.agregar_arista("A", "B")
    g.agregar_arista("A", "C")
    g.agregar_arista("B", "D")

    print(g)
    print("n =", g.num_vertices(), "m =", g.num_aristas())
    print("vecinos(A) =", g.vecinos("A"))

    # Probar getters
    etiquetas, M = g.get_matriz_adyacencia()
    lista = g.get_lista_adyacencia()
    # Probar setters
    g2 = Grafo(dirigido=False)
    g2.set_matriz_adyacencia(etiquetas, M)
    g3 = Grafo(dirigido=True)
    g3.set_lista_adyacencia(lista)
    print("\\nCopia g2 desde matriz:")
    print(g2)
    print("\\nCopia g3 (dirigido) desde lista:")
    print(g3)
