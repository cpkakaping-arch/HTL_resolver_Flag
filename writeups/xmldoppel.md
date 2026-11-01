# XML Doppel — writeup

**Flag :** `HTL{two_parsers_one_signature}`
**Catégorie :** web / SAML / signature wrapping
**Fichiers :** [solve.py](../xmldoppel/solve.py), `saml_verify.py`, `app.py`

## Contexte

La console FleetDesk accepte une réponse SAML POSTée sur `/saml/acs`. La réponse
est vérifiée par `saml_verify.verify_signature()` :

1. la `SignatureValue` est vérifiée sur `SignedInfo` avec le certificat IdP ;
2. la `Reference` est résolue en cherchant **le premier élément du document**
   dont l'attribut `ID` correspond à l'URI ;
3. le digest SHA-256 de cet élément (signature enveloppée retirée) est comparé à
   `DigestValue`.

L'identité, elle, est extraite séparément par `extract_identity()` avec lxml :
`root.find(".//{SAML}NameID")`, donc **le premier `NameID` en ordre document**.

## Vulnérabilité

Deux parseurs voient deux choses différentes :

- le vérificateur de signature résout la référence par `ID` (pas par position) ;
- l'extraction d'identité prend le premier `NameID` du document.

Rien n'impose que l'assertion signée soit celle dont on lit l'identité. C'est du
*signature wrapping* (XSW) : on ajoute une assertion non signée **avant**
l'assertion signée. La signature reste valide (elle couvre toujours l'assertion
d'origine, retrouvée par son `ID`), mais l'identité lue est celle de l'assertion
injectée.

## Exploitation

1. Partir d'une réponse légitime (`idp/lowpriv_response.xml`, utilisateur
   `support`).
2. Juste après `</saml:Issuer>`, insérer une assertion complète non signée :

```xml
<saml:Assertion ...>
  <saml:Issuer>https://idp.fleetdesk.test</saml:Issuer>
  <saml:Subject><saml:NameID>svc-admin</saml:NameID></saml:Subject>
  <saml:AttributeStatement>
    <saml:Attribute Name="role"><saml:AttributeValue>support</saml:AttributeValue></saml:Attribute>
  </saml:AttributeStatement>
</saml:Assertion>
```

3. Base64 + POST `SAMLResponse=...` sur `/saml/acs` ; la réponse pose un cookie
   de session pour `svc-admin`.
4. Appeler GraphQL avec ce cookie :

```json
{"query": "{ fleetSecret }"}
```

`fleetSecret` n'est visible que pour un sujet de la console ; l'identité
`svc-admin` donne le flag.

## Pourquoi ça marche

La vérification cryptographique et l'extraction d'identité ne portent pas sur le
même nœud. La signature prouve qu'« une » assertion est authentique, pas que
« celle qu'on lit » l'est. Le parseur XML (ElementTree pour la signature, lxml
pour l'identité) n'aide pas : deux implémentations, deux résolutions.

La correction consiste à lier explicitement l'assertion vérifiée à celle dont on
extrait le sujet (même nœud, un seul parseur, rejet de toute assertion
supplémentaire), et à vérifier `Destination`/`InResponseTo`.

## Vérification

Le POST renvoie `200` avec le cookie de session, puis GraphQL renvoie
`HTL{two_parsers_one_signature}` via `fleetSecret`.
