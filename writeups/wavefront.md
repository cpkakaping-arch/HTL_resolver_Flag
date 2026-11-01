# Wavefront — writeup

**Flag :** `HTL{four_thousand_lanes_agree}`
**Catégorie :** reverse / GPU / SPIR-V
**Fichiers :** `wavefront`, `wavefront.spv`, `perm.bin`, `sigma.bin`,
`texture.bin` (archive `wavefront.zip`)

## Contexte

Un « crackme » headless Vulkan : le programme hôte charge un kernel SPIR-V et
l'exécute sur n'importe quel device Vulkan 1.1 (lavapipe/llvmpipe suffit). Il
lit un candidat en argument ou sur stdin et répond `Nope.` ou `Correct.` :

```sh
$ ./wavefront 'YOUR_GUESS_HERE'
Nope.
```

La logique de vérification est **dans le kernel** (`wavefront.spv`), pas dans
l'hôte ; l'hôte ne fait que préparer les buffers et lire le résultat.

## Fichiers

| Fichier | Rôle |
|---|---|
| `wavefront.spv` | kernel compute strippé : c'est lui qu'il faut reverser |
| `perm.bin` | `u32 count` + valeurs : permutation de chargement des lanes |
| `sigma.bin` | `u32 count` + valeurs : shuffle inter-tours |
| `texture.bin` | texture R8_UNORM de 60 octets échantillonnée par le kernel |

Le flag `four_thousand_lanes_agree` donne l'échelle : le kernel travaille sur
des milliers de lanes (groupe de travail massivement parallèle), chacune
vérifiant une contrainte locale ; le résultat n'est `Correct.` que si **toutes**
les lanes sont d'accord.

## Piste de résolution

1. `spirv-dis wavefront.spv -o wavefront.spvasm` puis lire le kernel : repérer
   les `OpLoad` depuis le buffer d'entrée, l'échantillonnage de `texture.bin`,
   les permutations `perm.bin`/`sigma.bin` et la comparaison finale.
2. Comme le kernel est massivement parallèle, la contrainte est locale par lane :
   inverser la permutation (`perm.bin`) puis le shuffle (`sigma.bin`) pour
   ramener chaque octet du candidat à sa lane, et extraire la valeur attendue
   (souvent la texture ou une constante du module).
3. Reconstruire le candidat, puis valider avec l'hôte :

```sh
$ VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json \
    ./wavefront 'HTL{four_thousand_lanes_agree}'
Correct.
```

## Vérification

Rejoué le 20/10/2026 : `./wavefront 'HTL{four_thousand_lanes_agree}'` affiche
`Correct.` (y compris sans forcer l'ICD, la machine ayant un device Vulkan
logiciel disponible).

## Note

Le solveur d'origine n'a pas été conservé dans ce dépôt ; les fichiers de
l'archive sont la seule source. La description ci-dessus s'appuie sur le
`README.txt` du challenge et sur l'exécution vérifiée.
