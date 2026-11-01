# Writeups — HTL CTF

Une fiche par challenge résolu, avec le flag vérifié, la vulnérabilité, les
étapes reproductibles et la correction. Les solveurs sont dans les dossiers de
chaque challenge.

**23 flags** + les 6 réponses DFIR.

## Crypto

| Challenge | Flag | Technique | Fiche |
|---|---|---|---|
| Seam Split | `HTL{interior_bits_factor_together}` | IFP : moduli réalignés par décalage binaire + LLL, gcd | [seam-split.md](seam-split.md) |
| Byte Ladder | `HTL{ecb_leaks_one_byte_at_a_time}` | AES-ECB sans préfixe, oracle octet par octet | [byte-ladder.md](byte-ladder.md) |
| Orphic Seal | `HTL{one_unhashed_commitment_breaks_the_proof}` | preuve OR de Schnorr, engagement omis du transcript | [orphic-seal.md](orphic-seal.md) |
| Lattice Static | `HTL{the_fo_check_leaks_every_coefficient}` | oracle de déchiffrement, fuite coefficient par coefficient | [lattice-static.md](lattice-static.md) |
| Polyglot Vault | `HTL{one_ciphertext_many_keys}` | AES-GCM non commitant, GHASH linéaire | [polyglot-vault.md](polyglot-vault.md) |

## Web

| Challenge | Flag | Technique | Fiche |
|---|---|---|---|
| TokenGate | `HTL{alg_none_means_no_trust}` | JWT `alg:none` | [tokengate.md](tokengate.md) |
| XML Doppel | `HTL{two_parsers_one_signature}` | signature wrapping SAML, deux parseurs | [xmldoppel.md](xmldoppel.md) |
| Split Brain | `HTL{desync_splits_the_brain}` | request smuggling TE/CL + `Expect` | [splitbrain.md](splitbrain.md) |
| Redirace | `HTL{race_the_redirect_for_scope}` | `redirect_uri` userinfo/backslash + course sur le code | [redirace.md](redirace.md) |
| Archivist | `HTL{l3g4cy_l0c4t0rs_0utl1v3d_th3_p0l1cy}` | traversal de locator legacy | [archivist.md](archivist.md) |
| Vitrine | `HTL{r3s0lv3d_tw1c3_but_v4l1d4t3d_0nc3}` | DNS rebinding (TOCTOU de résolution) | [vitrine.md](vitrine.md) |
| Régie | `HTL{th3_w1nd0w_1s_4s_w1d3_4s_y0u_m4k3_1t}` | TOCTOU élargi par un import de 8000 lignes | [regie.md](regie.md) |

## Pwn

| Challenge | Flag | Technique | Fiche |
|---|---|---|---|
| Dead Reckoning | `HTL{two_lengths_one_overflow}` | heap overflow TLV (`tlv_len` vs `seg_len`), pivot ROP | [dead-reckoning.md](dead-reckoning.md) |
| Forge Collapse | `HTL{one_alias_the_jit_forgot}` | confusion de kind de tableau JIT → R/W arbitraire | [forge-collapse.md](forge-collapse.md) |
| Lacquerware | `HTL{leakless_tangerine_on_2_39}` | OOB read via `cap` forgé à la compaction | [lacquerware.md](lacquerware.md) |
| Sealskin | `HTL{the_verifier_was_wrong_about_one_range}` | fusion `min(off)` / `max(umax)` dans le vérifieur VM | [sealskin.md](sealskin.md) |

## Cloud / mesh

| Challenge | Flag | Technique | Fiche |
|---|---|---|---|
| Crosswire | `HTL{pin_the_subject_not_just_the_audience}` | politique OIDC : épingler `sub` (environnement) | [crosswire.md](crosswire.md) |
| Sidewinder | `HTL{a_dot_is_not_a_wildcard}` | `AuthorizationPolicy` : principal exact, pas de joker | [sidewinder.md](sidewinder.md) |

## Hardware / reverse

| Challenge | Flag | Technique | Fiche |
|---|---|---|---|
| Latticework | `HTL{the_fabric_remembers_the_flag}` | bitstream iCE40 → netlist, ordre des `INIT_*`, z3 | [latticework.md](latticework.md) |
| Pollstar | `HTL{the_executor_polls_in_your_order}` | crackme Rust, exécuteur | [pollstar.md](pollstar.md) |
| Palimpsest | `HTL{nested_vms_all_the_way_down}` | 20 micro-VM générées par LCG, anti-debug | [palimpsest.md](palimpsest.md) |
| Wavefront | `HTL{four_thousand_lanes_agree}` | kernel SPIR-V Vulkan, permutations de lanes | [wavefront.md](wavefront.md) |

## Forensics

| Challenge | Flag | Technique | Fiche |
|---|---|---|---|
| Slacktide | `HTL{erasure_coded_in_the_slack}` | canal caché dans `*_extra` ext4 + Reed-Solomon | [slacktide.md](slacktide.md) |
| poste07-triage | 6 réponses DFIR | LOLBin, tâche planifiée, corbeille, DPAPI, KeePass | [poste07-triage.md](poste07-triage.md) |

## État des vérifications

- **Rejoués le 20/10/2026** : Seam Split (déchiffrement local + `/factor`),
  Pollstar, Palimpsest, Wavefront (`Correct.` en local).
- Les autres fiches s'appuient sur les solveurs du dépôt et le journal de
  vérification du 19/10 (instance réelle).
- Vitrine et Régie n'ont pas de copie locale du challenge : leur fiche décrit la
  technique validée sur l'instance, sans code source à l'appui.

## Leurres à ne pas soumettre

`HTL{nanoseconds_tell_no_tales}` (Slacktide), les `HTL{dev_default_*}`, et
`HTL{LOCAL_TEST_SECRET_1234567890}` (build local dead-reckoning).
