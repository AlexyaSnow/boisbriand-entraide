# Signaler une vulnérabilité

Pour joindre la personne responsable de la sécurité d’Entraide Boisbriand,
[envoyez un signalement privé sur GitHub](https://github.com/AlexyaSnow/boisbriand-entraide/security/advisories/new).
Décrivez la fonctionnalité concernée, la version ou la révision utilisée et les
conséquences observées. Gardez les détails sensibles dans ce canal privé.

AlexyaSnow accuse réception dans les sept jours calendaires. La mainteneuse
et la personne qui signale le problème utilisent le fil privé pour confirmer
l’impact, suivre le correctif et convenir du moment de la divulgation.
Pour les vulnérabilités confirmées, la mainteneuse publie un
[avis de sécurité](https://github.com/AlexyaSnow/boisbriand-entraide/security/advisories)
indiquant les versions concernées, l’impact et les mesures à prendre.

## Gestion des secrets

Conservez les identifiants de production dans un coffre de secrets ou dans un
fichier local protégé accessible au seul compte du service concerné. Utilisez
les secrets GitHub Actions uniquement pour les tâches CI qui en ont besoin.
Utilisez des identifiants distincts pour les tests, le déploiement et les
sauvegardes. Les journaux, issues, dépôts et rapports ne doivent contenir
aucune valeur secrète.

La mainteneuse inventorie le propriétaire, la portée et l’échéance de chaque
identifiant dans un registre privé. Lors d’une exposition, d’un départ ou à
l’échéance, créez un remplaçant, mettez à jour les consommateurs autorisés,
vérifiez leur fonctionnement et révoquez l’ancien accès. Pour une clé de
sauvegarde, vérifiez aussi la restauration d’une copie avant de retirer la
clé dont elle dépend. Consignez les dates et le résultat dans le registre.

## Dépendances et analyse statique

Pour chaque pull request, examinez l’inventaire verrouillé des dépendances
avec OSV-Scanner. Un paquet identifié comme malveillant doit être retiré.
Toute vulnérabilité connue signalée bloque la fusion jusqu’à correction.
Une licence absente, inconnue ou dont les obligations ne peuvent pas être
respectées exige une revue et une résolution avant toute livraison.
Conservez les avis et obligations des composants tiers lors de la distribution.

Analysez le code JavaScript, TypeScript et Python avec les requêtes de sécurité
CodeQL. Traitez tout résultat avant la fusion. Un échec d’analyse exige une
nouvelle exécution réussie. Avant une version officielle, la mainteneuse
vérifie les résultats SCA et SAST sur le commit candidat et résout les
violations de sécurité et de licence.

Un classement « non affecté » pour une dépendance exige un document OpenVEX
identifiant le produit et sa révision, le composant, l’avis de vulnérabilité,
la justification technique et la date. Réévaluez-le lors d’un changement
du composant ou de son utilisation. Toute exception doit être examinée
individuellement avant une modification des contrôles.
