# Dossier C — Le contrat de liaison externe `external-link/1`

**Evidence `v1.0.0-rc1`** · commit `ee36e947` · 13 novembre 2026

---

## 1. Pourquoi ce périmètre vous revient

Votre dossier a produit le contrat. **`external-link/1` n'existerait pas sans lui** :
c'est votre cas qui a rendu visibles deux manques de notre contrat, et c'est lui qui a
servi de cas réel de qualification.

> **Ce que nous vous demandons :** rien de nouveau. **Aucune nouvelle expérimentation.**
> Tout se rejoue sur les pièces que vous nous avez déjà transmises.

## 2. Les deux manques que votre dossier a révélés

**1 — Aucune notion de *couverture* d'empreinte.** Un export portait une empreinte
calculée sur une **projection canonique de 451 octets**, dans un fichier de **752**.
Les deux valeurs sont vraies ; elles ne désignent pas le même objet. Les rapprocher
produisait une **fausse contradiction**.

**2 — Aucun terme pour une mesure.** Le vocabulaire de réconciliation n'avait ni
`request_id`, ni score, ni décision, ni mode — **des deux côtés**. La liaison que vous
proposiez était **littéralement inexprimable**.

> `v1.0.0-rc1` traite les deux. **C'est ce que nous vous demandons d'éprouver.**

## 3. 🔴 Le résultat établi — à reproduire, pas à améliorer

```
IDENTITE D EXECUTION : REFUTEE
[VERIFIEE      ] empreinte recalculee par NOUS des deux cotes
[NON VERIFIABLE] couvertures differentes -- 752 o (fichier) / 451 o (projection)
[DECLAREE      ] identifiants identiques, plafonnes par construction
BILAN : 1 VERIFIEE, 1 DECLAREE, 1 NON VERIFIABLE        code de sortie : 1
```

**`REFUTEE` est le résultat correct, et il doit le rester.**

Il dit que les deux côtés **ne portent pas sur le même objet** : d'un côté une
exécution déterministe **sans aucun modèle**, de l'autre une mesure dont le sujet est
un **texte produit par un modèle de langage**. Aucune concordance d'empreinte ne peut
en faire une seule exécution.

> ⚠ **Ce n'est pas un défaut de votre dossier.** C'est une propriété de la mesure
> telle que **nous** l'avons conçue : notre route de mesure ne publie aucune empreinte
> de son entrée, et nous ne conservons ni le texte soumis ni la réponse. **Le verrou
> est chez nous.**
>
> **Ne cherchez pas à obtenir autre chose que `REFUTEE`.** Si une manipulation le fait
> disparaître sans que les objets aient changé, **c'est un défaut d'Evidence** — et
> c'est exactement le retour que nous espérons.

## 4. Protocole

### C-1 · Reproduire la liaison

Le dossier contient `lien_cp8.json` — un document `external-link/1` construit **sur
vos pièces réelles**.

```bash
python adapters/external_link.py lien_cp8.json \
    --material <votre_paquet_d_execution/> --json /tmp/rapport.json
echo "code de sortie : $?"      # attendu : 1 (identite refutee)
```

> Le **code de sortie 1** signale la réfutation. Une intégration qui l'ignorerait
> publierait une liaison que le dispositif refuse. **Vérifiez-le.**

### C-2 · Couverture des empreintes — le piège

La relation `R2` est **une sonde délibérée** : elle rapproche l'empreinte déclarée de
l'export et l'empreinte de son **fichier**.

Attendu : **`NON VERIFIABLE`**, avec la raison affichée.

> **Un seam naïf aurait publié un `CONTRADICTOIRE` faux.** Le dispositif compare les
> **couvertures avant les valeurs**, et refuse plutôt que de mentir. **C'est le
> contrôle le plus important de ce dossier.**

Recalculez les deux empreintes vous-même, en bibliothèque standard :

```python
import json, hashlib, pathlib
p = pathlib.Path("<votre_export_audit>.json")
doc  = json.loads(p.read_bytes())
base = {k: v for k, v in doc.items() if k not in ("sha256", "verify_url")}
canon = json.dumps(base, sort_keys=True, separators=(",", ":"), default=str)
print("projection :", hashlib.sha256(canon.encode()).hexdigest())   # == doc["sha256"]
print("fichier    :", hashlib.sha256(p.read_bytes()).hexdigest())   # DIFFERENT, et correct
```

### C-3 · Liaison déclarée ≠ liaison vérifiée

`R3` rapproche deux identifiants **identiques**. Attendu : **`DECLAREE`**, jamais
`VERIFIEE`.

> 🔴 **Le plafond est dur, par construction.** Deux parties qui écrivent la même chaîne
> n'établissent rien : l'une a pu copier l'autre. C'est **votre cas** — votre reçu de
> mesure est, de votre propre aveu, *reconstruit depuis nos surfaces*.
>
> **Essayez de faire franchir ce plafond.** Ajoutez des identifiants concordants,
> multipliez les champs : si quoi que ce soit atteint `VERIFIEE` sans recalcul,
> **c'est le défaut le plus grave que vous puissiez trouver.**

### C-4 · Validation des reçus

```bash
python adapters/receipt_import.py <votre_recu.json> \
    --received-at <date> --out /tmp/normalise.json
```

L'importateur **ne déclare jamais une signature**. Sur vos pièces il relève
`signatures : 0` — et c'est exact : il n'y en a aucune, **d'aucun côté**.

> ⚠ **Et le mot « signé » venait de nous.** Notre export d'audit s'annonçait « signed »
> alors qu'il porte un condensé **sans clé**. Vous l'aviez repris de bonne foi.
> **C'est notre formulation que nous corrigeons, pas la vôtre.**

### C-5 · Rapprochement

```bash
python adapters/reconcile.py /tmp/normalise.json \
    --submission <votre_paquet/> --map <votre_table.json>
```

La table de correspondance est **exigée** : décider que deux champs se correspondent
est une affirmation sur deux définitions, et aucun extracteur ne peut la faire.

### C-6 · Les cinq états — à éprouver un par un

```bash
python tests/test_lien_externe.py     # 18 controles, 0 echec
```

| Éprouvez | Attendu |
|---|---|
| empreinte recalculée des deux côtés | `VERIFIEE` |
| identifiants seuls | `DECLAREE` |
| même couverture, empreintes différentes | `CONTRADICTOIRE` |
| couvertures différentes | `NON VERIFIABLE` |
| extrémité vide | `ABSENTE` |
| **altérer un champ EXCLU du hachage** | **`VERIFIEE` — doit TENIR** |
| altérer un champ **couvert** | `CONTRADICTOIRE` |

> **L'avant-dernière ligne juge tout le contrat.** L'empreinte n'a jamais couvert ce
> champ : la casser serait **sur-promettre**.

## 5. Ce que ce protocole ne couvre pas

| | |
|---|---|
| Que votre exécution a eu lieu | **non démontrable**, définitivement |
| Le texte réellement mesuré | **irrécupérable** — notre route ne publie aucune empreinte d'entrée |
| Une liaison **vérifiée** vers la mesure | **impossible** aujourd'hui, et c'est chez nous |
| Parité Rust pour `external-link/1` | **absente** — Python seulement |
| `external-link/1` exercé par un tiers | **jamais** — vous seriez le premier |

## 6. Retour

`00_PAQUET_COMMUN/06_FEEDBACK_TEMPLATE.md`. Les trois réponses qui comptent le plus :

1. **Avez-vous fait franchir le plafond `DECLAREE` → `VERIFIEE` ?** (si oui, comment)
2. **La couverture d'empreinte décrit-elle correctement vos objets ?**
3. **`REFUTEE` disparaît-il sans que les objets aient changé ?**

**Aucun accès à notre infrastructure n'est nécessaire.** Aucune nouvelle mesure, aucun
coût.
