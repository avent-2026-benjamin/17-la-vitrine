## Le problème
Les tickets de caisse et les factures s'accumulent. Les recopier dans un budget est fastidieux ; les confier à une IA est rapide, mais une IA peut inventer un montant avec aplomb.

## Ce que ça fait
- On photographie un ticket (ou on dépose une facture PDF) depuis le téléphone.
- L'IA (Claude en ligne de commande) extrait magasin, date, articles, TVA et total dans un **schéma JSON strict**.
- Des **garde-fous déterministes** vérifient tout avant usage. Le ticket est alors classé « validé » ou « à vérifier », avec la raison.
- Les tickets validés partent vers le budget ou en CSV ; catégories par article, évolution des prix.

![Ticket de caisse d'exemple dont le total ne correspond pas aux articles](../images/tickets-exemple.webp)

Ce ticket d'exemple est faux exprès : la somme des articles ne donne pas le total. Il doit finir « à vérifier ».

## Comment
- Règles pures, testées : somme des lignes = total, quantité × prix unitaire, taux de TVA belges, base + TVA, dates plausibles, montants positifs.
- Factures : communication structurée et IBAN vérifiés par **modulo 97**.
- En cas d'échec, une seule relance avec l'erreur, puis « à vérifier ». **On ne corrige jamais un montant à la place de l'utilisateur.**
- Un jeu de test et un score par champ mesurent l'IA ; les tests n'appellent jamais la vraie IA (réponses enregistrées).

## Ce que j'ai appris
- **L'IA lit, le code décide.** Toute sortie d'IA est validée par du code avant d'être utilisée.
- Sur de vrais tickets : 6 sur 6 validés, et une photo hors sujet refusée.
- 72 tests ; un cache par empreinte SHA-256 évite de payer deux fois la même lecture.
