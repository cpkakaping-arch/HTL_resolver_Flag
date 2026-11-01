# Forge Collapse — writeup

**Flag :** `HTL{one_alias_the_jit_forgot}`
**Catégorie :** pwn / JIT / type confusion
**Fichiers :** [exploit.py](../forge-collapse/exploit.py), `README.md`, `engine.c`

## Contexte

`forge` est un petit moteur JavaScript avec un JIT. Le protocole envoie un
programme, le moteur l'exécute et renvoie tout ce que `send(x)` émet. Les valeurs
sont NaN-boxées :

```
double : rawbits(v) + (1 << 48)
pointeur : p            (arène sous 1 << 48)
```

Les tableaux spécialisent leur stockage : `KIND_DOUBLE` (doubles bruts) ou
`KIND_OBJECT` (cellules boxées).

## Vulnérabilité

Le *kind* est un drapeau **par tableau**, mais une écriture d'une valeur dont la
représentation ne correspond pas au kind courant ne réécrit que **le slot
écrit**, puis bascule le drapeau du tableau entier. Le tableau reste donc avec
des slots bruts alors qu'il se déclare `KIND_DOUBLE` (et inversement).

Conséquence : on peut lire un pointeur comme un double (fuite) et écrire un
double qui sera interprété comme un pointeur (faux objet). `Array.elements` est
un champ pointeur à l'offset +16 ; en plantant un faux en-tête de tableau dans
le buffer d'éléments d'un vrai tableau, on obtient une primitive de
lecture/écriture 8 octets arbitraire.

## Exploitation

1. **Fuite** : `lk = [2.0, car]` puis `send(lk[1])` : le pointeur vers le
   tableau `car` est lu comme un double. On récupère son adresse (`sc`).
2. **Faux tableau** : dans `A`, on écrit les champs d'un en-tête `Array`
   (`celltype=0`, `kind=OBJECT`, `length=0`, `capacity=0xFFFFFF`,
   `elements=&fooCell->code`), puis on récupère le pointeur vers ce faux
   en-tête en relisant `A[4]` après avoir rebasculé le kind.
3. **Arbitrary R/W** : `p = A[4]` donne un tableau dont `elements` pointe sur
   `FuncCell.code` (l'entrée native de la fonction JIT `foo`). Lire `p[0]`
   donne l'adresse de la page RWX.
4. **Shellcode** : réécrire la page de code JIT avec un shellcode
   `open("/srv/flag.txt") / read / write(1)`, puis appeler `foo(car)`.

```python
src += "A[2] = jc;\n"            # elements -> page JIT
for off in range(0, len(sc), 8):
    src += "p[%d] = u64(%d, %d);\n" % (off // 8, v >> 32, v & 0xFFFFFFFF)
src += "foo(car);\n"
```

## Pourquoi ça marche

La transition de kind est une opération *par slot* qui prétend être *par
tableau* : c'est un alias entre deux représentations incompatibles. Toute la
chaîne (fuite → faux objet → R/W → RWX) découle de cette incohérence. Les passes
JIT « dead-slot » et « checkmap » sont des leurres pour cette chaîne.

## Correction

- Transitionner le tableau en réécrivant **tous** les slots (ou allouer un
  nouveau backing store), jamais en changeant le drapeau seul.
- Ne pas exposer de pointeur brut dans un tableau `KIND_DOUBLE`.
- W^X sur les pages de code JIT, et validation de `elements` avant tout accès.

## Vérification

L'exploit relancé sur `pwn:30001` affiche le contenu de `/srv/flag.txt` :
`HTL{one_alias_the_jit_forgot}`.
