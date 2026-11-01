# Dead Reckoning — writeup

**Flag :** `HTL{two_lengths_one_overflow}`
**Catégorie :** pwn / bare-metal ARM / heap overflow
**Fichiers :** [exploit.py](../dead-reckoning/exploit.py), `README.md`, `src/firmware.c`

## Contexte

Firmware Cortex-M3 (QEMU `mps2-an385`) exposant un protocole TLV sur UART0 :

```
u8 magic 'D','R', u8 version, u8 cmd, u16 seg_len, u16 body_len
```

`STORE` alloue un buffer de session à la taille `tlv_len` du premier record,
puis le réutilise. `OPEN` alloue un TCB (64 octets) juste après. `REPORT`
appelle `g_task->ops->report(g_task)`.

La page flash `0x0000C000` contient un secret de maintenance ; seule la routine
interne `flash_read` (0x8081) la lit, et aucune commande n'y mène.

## Vulnérabilité

`cmd_store` valide `tlv_len` (la longueur du record TLV) mais copie `seg_len`
octets (la longueur annoncée dans l'en-tête de trame) : deux longueurs, un seul
contrôle. Le dépassement est donc contrôlé et peut dépasser la taille allouée.
Le heap est un first-fit à boundary tags inline (`size|1`, `prevsz`), et le
contrôle de cohérence n'est fait qu'au prochain `alloc`, pas au `memcpy`.

## Exploitation

1. `STORE` avec `tlv_len = 8` : le buffer fait 16 octets (8 + en-tête).
2. `OPEN` : le TCB (72 octets) est alloué juste après.
3. `STORE` avec `tlv_len = 0`, `seg_len = 320` : la copie déborde dans le TCB.
   Le payload réécrit :
   - les boundary tags du chunk TCB avec des valeurs cohérentes (72|1, prevsz=16)
     pour passer le prochain scan ;
   - `tcb->ops = heap + 0x100` (faux `task_ops`, `report = svc_restore_ctx|1`) ;
   - `tcb->piv = heap + 0x120` (fausse pile).
4. `REPORT` appelle le pointeur :

```text
svc_restore_ctx (0x8001) : ldr r1,[r0,#12] ; mov sp,r1 ; pop {r0,pc}
    -> r0 = 0x0000C000 (page secrète), pc = svc_set_len (0x8041)
svc_set_len (0x8041)     : pop {r1,pc}
    -> r1 = 128, pc = flash_read (0x8081)
```

`flash_read` envoie la page secrète sur l'UART jusqu'au NUL, puis redémarre.

## Pourquoi ça marche

- Confusion de longueurs (`tlv_len` vs `seg_len`) : la validation ne porte pas
  sur la taille réellement copiée.
- Absence de safe-linking / canary sur le heap et TCB adjacent.
- Pointeur de fonction dans une structure adjacente au buffer : un overflow de
  quelques dizaines d'octets suffit.
- Adresses fixes (pas d'ASLR) et routines de service à adresses connues : le
  ROP/pivot est déterministe.

## Correction

- Copier `min(seg_len, tlv_len)` et valider `seg_len` contre la capacité réelle.
- Vérifier l'intégrité des boundary tags avant toute écriture, ou utiliser des
  chunks séparés par des guard pages.
- Ne pas stocker de pointeurs de fonction dans une structure voisine d'un buffer
  contrôlé ; préférer un index de dispatch validé.

## Vérification

L'exploit relancé sur `pwn:30003` renvoie
`HTL{two_lengths_one_overflow}`.
