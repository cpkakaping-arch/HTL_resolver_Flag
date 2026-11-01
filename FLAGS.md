# Flags — récapitulatif

Dernière vérification : 20/10/2026 (Seam Split, Pollstar, Palimpsest et
Wavefront rejoués ; le reste le 19/10 contre l'instance réelle).

## Session du 20/10

| Challenge | Flag | Vérification |
|---|---|---|
| Seam Split | `HTL{interior_bits_factor_together}` | facteur 400 bits sur `N_2`, déchiffrement local **et** `POST /factor` |

## Nouveaux flags (session du 19/10)

| Challenge | Flag | Vérification |
|---|---|---|
| TokenGate | `HTL{alg_none_means_no_trust}` | `GET /admin/board` avec JWT `alg:none` |
| XML Doppel | `HTL{two_parsers_one_signature}` | assertion SAML non signée + alias GraphQL, `fleetSecret` |
| Byte Ladder | `HTL{ecb_leaks_one_byte_at_a_time}` | oracle `/enc` ECB octet par octet |
| Orphic Seal | `HTL{one_unhashed_commitment_breaks_the_proof}` | `/enroll` puis `/mint` |
| Lattice Static | `HTL{the_fo_check_leaks_every_coefficient}` | oracle `/decap`, tag + MAC recalculés |
| Split Brain | `HTL{desync_splits_the_brain}` | smuggling TE/CL + `Expect: 100-continue`, export console |
| Redirace | `HTL{race_the_redirect_for_scope}` | redirect `\@` + course sur `/token`, `/resource` |
| Vitrine | `HTL{r3s0lv3d_tw1c3_but_v4l1d4t3d_0nc3}` | rebinding DNS vers `127.0.0.1:8081/flag` |
| Régie | `HTL{th3_w1nd0w_1s_4s_w1d3_4s_y0u_m4k3_1t}` | `/bulletin/sealed` lu pendant l'import de 8000 lignes |
| Sealskin | `HTL{the_verifier_was_wrong_about_one_range}` | `scratch[64]` (handler_idx) via merge `off` non sound |
| Crosswire | `HTL{pin_the_subject_not_just_the_audience}` | politique avec `sub = repo:acme-corp/urlmin-deploy:environment:production` |
| Archivist | `HTL{l3g4cy_l0c4t0rs_0utl1v3d_th3_p0l1cy}` | traversal `arc:__+__` → worker.conf → classe `pv66d45990` → `sealed/RC-7731-JC86G0/flag.txt` |

## Flags déjà vérifiés

| Challenge | Flag | Vérification |
|---|---|---|
| Pollstar | `HTL{the_executor_polls_in_your_order}` | binaire local, `Correct.` |
| Palimpsest | `HTL{nested_vms_all_the_way_down}` | binaire local, `Correct.` |
| Wavefront | `HTL{four_thousand_lanes_agree}` | binaire local, `Correct.` |
| Dead Reckoning (= copie `cacul_estime`) | `HTL{two_lengths_one_overflow}` | exploit relancé sur `pwn:30003` |
| Forge Collapse | `HTL{one_alias_the_jit_forgot}` | exploit relancé sur `pwn:30001` |
| Lacquerware | `HTL{leakless_tangerine_on_2_39}` | exploit relancé sur `pwn:30004` |
| Slacktide | `HTL{erasure_coded_in_the_slack}` | `solve.py` relancé, RS OK |
| Polyglot Vault | `HTL{one_ciphertext_many_keys}` | `POST /unlock` relancé |
| Sidewinder | `HTL{a_dot_is_not_a_wildcard}` | `POST /apply`, `passed:true` |
| Latticework | `HTL{the_fabric_remembers_the_flag}` | oracle local **et** `reven:31001`, `valid 1` |

## Non résolus

| Challenge | État | Piste / blocage |
|---|---|---|
| Resonant | pas de flag | WAV 7,6 s, deux pistes de notes (~2-3 kHz et ~18-21 kHz, pas de 0,4 s) + préambule FSK ; mapping notes→octets et clé non déterminé |

## Réponses DFIR (poste07-triage)

| # | Réponse |
|---|---|
| DFIRx01 | `curl.exe_T1105` |
| DFIRx02 | `MiseAJourVLC_T1053.005` |
| DFIRx03 | `2026-10-18T16:11:00Z` |
| DFIRx04 | `objectifsecurite` |
| DFIRx05 | `adm.ent.b12:ent-lycee-adm1n-2026` |
| DFIRx06 | `b12_pwn3d_2026` |

## Leurres (ne pas soumettre)

- `HTL{nanoseconds_tell_no_tales}` — leurre `/logs` de Slacktide
- `HTL{dev_default_polyglotvault}`, `HTL{dev_default_deadreckoning}`,
  `HTL{dev_default_lacquerware}`, `HTL{dev_default_seamsplit}`,
  `HTL{dev_default_byteladder}`, `HTL{dev_default_orphic}`,
  `HTL{dev_default_latticestatic}`, `HTL{dev_default_tokengate}`,
  `HTL{dev_default_xmldoppel}`, `HTL{dev_default_splitbrain}`,
  `HTL{dev_default_sealskin}`, `HTL{dev_default_redirace}` — fallbacks
  de développement des Dockerfiles
- `HTL{LOCAL_TEST_SECRET_1234567890}` — secret du build local dead-reckoning

## Writeups

Toutes les fiches (23 flags + DFIR) sont indexées dans
[writeups/README.md](writeups/README.md) : vulnérabilité, exploitation,
correction et vérification pour chaque challenge.

## Solveurs ajoutés

- [byte-ladder/solve.py](byte-ladder/solve.py)
- [orphic-seal/solve.py](orphic-seal/solve.py)
- [xmldoppel/solve.py](xmldoppel/solve.py)
- [lattice-static/solve.py](lattice-static/solve.py)
- [splitbrain/solve.py](splitbrain/solve.py)
- [redirace/solve.py](redirace/solve.py)
- [sealskin/solve.py](sealskin/solve.py)
- [archivist/solve.py](archivist/solve.py)
- [seam-split/solve.py](seam-split/solve.py)
- [crosswire/trust-policy.json](crosswire/trust-policy.json) (politique durcie)
