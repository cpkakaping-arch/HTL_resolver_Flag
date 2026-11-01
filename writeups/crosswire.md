# Crosswire — writeup

**Flag :** `HTL{pin_the_subject_not_just_the_audience}`
**Catégorie :** cloud / CI-CD / OIDC
**Fichiers :** [trust-policy.json](../crosswire/trust-policy.json), `deploy.yml`, `captured-token.jwt`, [apply.sh](../crosswire/apply.sh)

## Contexte

Le workflow `acme-corp/urlmin-deploy` n'utilise pas de clés AWS longue durée : il
demande un token OIDC à GitHub Actions, puis l'échange contre le rôle
`github-deploy-role` (`sts:AssumeRoleWithWebIdentity`). La politique de confiance
du rôle décide **qui** peut effectuer cet échange.

Le token capturé (`captured-token.jwt`) provient d'un run qui n'était pas le
déploiement de production. La politique initiale était trop large : elle
autorisait l'audience sans contraindre le sujet (`sub`).

## Vulnérabilité

Une politique qui ne vérifie que `aud: sts.amazonaws.com` accepte **n'importe
quel** token OIDC émis pour AWS par le fournisseur GitHub — donc n'importe quel
workflow, n'importe quelle branche, n'importe quel événement (PR, issue,
`pull_request_target`, workflow d'un fork, etc.).

Le `sub` est la seule claim qui identifie réellement le contexte d'exécution :

```
repo:acme-corp/urlmin-deploy:environment:production
```

Sans contrainte sur `sub`, un workflow non-production (celui du token capturé)
peut assumer le rôle et écrire dans le bucket d'artefacts de production.

## Exploitation (côté attaquant)

1. Créer/modifier un workflow dans un dépôt autorisé (ou un événement non
   protégé) qui demande un token OIDC avec `aud=sts.amazonaws.com`.
2. L'échanger contre `github-deploy-role` : la politique n'exigeant que
   l'audience, l'échange réussit.
3. Utiliser les permissions du rôle (écriture du bucket de production) — c'est
   exactement le contexte du token capturé pendant l'incident.

## Correction

Épingler **le sujet** en plus de l'audience, et un seul contexte de workflow :

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Federated": "arn:aws:iam::000000000000:oidc-provider/token.actions.githubusercontent.com"},
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {
      "StringEquals": {
        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
        "token.actions.githubusercontent.com:sub": "repo:acme-corp/urlmin-deploy:environment:production"
      }
    }
  }]
}
```

C'est la politique soumise et acceptée. Points clés :

- `sub` avec l'environnement `production` : seuls les runs approuvés pour cet
  environnement obtiennent le token ;
- `aud` exact (`StringEquals`, pas `StringLike`) ;
- pas de `*` dans le sujet : un joker sur `repo:` ou sur la branche rouvre la
  porte aux PR et aux forks.

## Vérification

`sh apply.sh "$GRADER"` renvoie le verdict et le flag
`HTL{pin_the_subject_not_just_the_audience}` lorsque la politique rejette le
contexte de l'incident **et** garde le déploiement réel fonctionnel.
