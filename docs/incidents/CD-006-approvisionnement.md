# CD-006 — Approvisionnement sans scripts reseau

## Decision

Separer le telechargement des ressources de
leur installation et de leur execution.

## Experience XXL-02A

- Archives npm verifiees par SHA-512.
- Moteurs Prisma verifies par SHA-256.
- Installation et generation hors ligne.
- Compilation Next.js : 36,6 secondes.
- Generation statique : 14/14.
- Tests Python : 142/142.
- Production operationnelle apres experience.

## Industrialisation

Le module d'approvisionnement controle les
origines HTTPS, refuse les redirections et
verifie les empreintes avant installation.

Le confinement refuse le partage reseau.

Les versions Prisma non qualifiees sont refusees.

## Limites

Les empreintes Prisma proviennent de binaires
precedemment observes. Elles ne constituent
pas une attestation independante de provenance.

La reserve locale doit etre qualifiee de nouveau
lors d'une evolution des moteurs.

La verification du fonctionnement autonome
de la livraison reste obligatoire avant activation.
