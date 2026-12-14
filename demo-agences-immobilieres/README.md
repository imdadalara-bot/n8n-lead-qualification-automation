# Démo : répondre à chaque demande immobilière en quelques secondes

> Démo pour agences immobilières · par **Imdad Alara**, automatisation & IA

<p align="center"><img src="images/parcours.png" alt="Une demande de vente arrive un samedi à 22h12 : elle est qualifiée, Claire reçoit une réponse et le négociateur est alerté dans la même minute" width="100%"></p>

## Le problème

Une demande arrive le soir, le week-end ou pendant une visite. Personne ne peut répondre tout de suite, et le prospect contacte une autre agence entre-temps. Le lendemain, il faut encore trier : qui est un vrai vendeur, qui a son financement, qui ne fait que regarder ?

## Ce que fait l'automatisation

1. **Elle reçoit chaque demande**, du formulaire du site ou des emails des portails d'annonces.
2. **Elle la qualifie** avec un score sur 100 : type de projet, financement, délai, téléphone, précision du message. Chaque point du score est expliqué.
3. **Elle répond au prospect** dans la minute, avec un message adapté à son niveau.
4. **Elle prévient le bon négociateur** pour les demandes chaudes, relance les tièdes à J+2 et inscrit les froides aux alertes de nouveaux biens.

| Niveau | Score | Ce qui se passe |
|---|---|---|
| Chaud | 70 et plus | Alerte immédiate au négociateur + créneau de rappel proposé |
| Tiède | 40 à 69 | Réponse personnalisée + relance automatique à J+2 |
| Froid | moins de 40 | Réponse + inscription aux alertes de nouveaux biens |

## Testé sur 4 demandes

<p align="center"><img src="images/demandes.png" alt="4 demandes de test : vendeuse pressée 95/100 chaud, acheteur financé 90/100 chaud, acheteur en réflexion 55/100 tiède, curieux location 15/100 froid" width="100%"></p>

Ces résultats sont produits par le code de qualification ([`qualification-immo.js`](qualification-immo.js)) sur les demandes de [`demandes-exemple.json`](demandes-exemple.json) :

```bash
node demo-agences-immobilieres/test-qualification.js
# 4/4 demandes classées comme attendu
```

Le circuit complet (réception, score, réponse, aiguillage) est le **workflow n8n** de ce dépôt, testé sur n8n Cloud : voir le [workflow et ses tests](../README.md). Pour une agence, son nœud de score est remplacé par cette logique immobilière.

## Ce qui s'adapte à votre agence

- les critères et leurs points (par exemple : priorité aux vendeurs, ou à un secteur) ;
- le texte des réponses, avec votre ton et votre signature ;
- l'outil d'alerte : SMS, email, WhatsApp, Slack ou votre logiciel de transaction ;
- les sources : site, SeLoger, Leboncoin, Bien'ici, ou tout portail qui envoie un email par demande.

## Me contacter

Je peux vous montrer en 15 minutes ce que cela donnerait avec vos propres demandes, sans engagement.

**Imdad Alara** · imdadalara@gmail.com · [LinkedIn](https://www.linkedin.com/in/imdad-alara-530a97380)
