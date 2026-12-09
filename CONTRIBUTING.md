# Contribuer à Entraide Boisbriand

Pour proposer un changement, ouvrez une issue décrivant le besoin ou une
pull request vers `main`. Pour une vulnérabilité, utilisez le canal privé
indiqué dans [SECURITY.md](SECURITY.md).

Travaillez sur une branche dédiée. Décrivez le comportement attendu, ajoutez
les tests correspondant au changement et indiquez comment les reproduire.
La CI installe les dépendances avec `npm ci` sous Node.js 22, lance
`npm test`, les suites Python dans `tests/deploiement` et `tests/maintenance`,
puis `npm run build` et `npx tsc --noEmit`. Consultez le
[workflow CI](.github/workflows/ci.yml) pour les commandes exactes.

Chaque personne qui crée un commit doit avoir le droit de soumettre cette
contribution et l’attester conformément au
[Developer Certificate of Origin 1.1](https://developercertificate.org/).
Utilisez `git commit -s` pour ajouter votre propre ligne
`Signed-off-by: Nom <adresse>`. Ne signez pas pour une autre personne.

## Responsabilités

AlexyaSnow est la seule mainteneuse ayant accès aux ressources sensibles
du projet. Elle administre le dépôt GitHub, examine les contributions,
gère les déploiements, l’hébergement et les sauvegardes, et reçoit les
signalements privés de sécurité. Les autres personnes peuvent proposer et
discuter des changements via les issues et les pull requests publiques.

Avant toute élévation de privilèges, la mainteneuse vérifie l’identité et le
rôle de la personne, ses contributions antérieures, la ressource concernée et
le besoin d’accès. Elle consigne la décision et une date de réexamen dans un
registre privé, limite les droits à la tâche et les retire à son terme.
