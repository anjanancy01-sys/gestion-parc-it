# Étape 1 — Analyse et Conception : Gestion de Parc Informatique

## 1. Périmètre fonctionnel
- Référentiels : Utilisateurs (avec rôles), Personnes (détenteurs/employés), Services, Sites, Emplacements, Catégories, Marques, Modèles.
- Inventaire : Équipements avec code inventaire unique, catégorie, modèle/marque, localisation/affectation, cycle de vie et états.
- Mouvements & Affectations : Historique complet des affectations (utilisateurs/services/emplacements), transferts, prêts et retours.
- Maintenance : Incidents liés à un équipement + interventions techniques (technicien, diagnostic, actions réalisées).
- Pilotage & Audit : Tableau de bord, recherche/filtres/pagination, exports CSV, journalisation des opérations critiques.

## 2. Rôles et contrôle d'accès (côté serveur)
1. Administrateur : gestion des comptes, rôles, référentiels, accès global, audit.
2. Gestionnaire du parc : gestion des équipements, affectations, mouvements, prêts/retours, réforme/archivage.
3. Technicien : consultation des équipements, création/suivi des incidents et interventions.
4. Responsable / Consultation : lecture seule des tableaux de bord, fiches autorisées et rapports/exports autorisés.

## 3. Règles métier clés
- Code inventaire unique obligatoire par équipement.
- États obligatoires : En stock, En service, En réparation, Hors service, Réformé.
- Interdiction d'affecter un équipement Réformé.
- Interdiction de cumuler deux affectations actives incompatibles sur un même équipement.
- Traçabilité : chaque affectation et chaque mouvement est historisé ; chaque incident est lié à un équipement ; chaque intervention enregistre technicien, diagnostic et actions.
- Pas de suppression physique des équipements ayant un historique : privilégier la réforme ou l'archivage.
- Journalisation des actions importantes.

## 4. Architecture Django modulaire proposée
- `accounts` : Utilisateur personnalisé (ou extension de User + profil/rôle), gestion des rôles et permissions.
- `referentiels` : Personne, Service, Site, Emplacement, Catégorie, Marque, Modèle.
- `equipements` : Équipement, historique d'état/archivage/réforme, recherche, filtres, export CSV.
- `mouvements` : Affectation, Mouvement (transfert, prêt, retour) et règles de cohérence.
- `incidents` : Incident et Intervention technique.
- `dashboard` : Indicateurs de synthèse, vues analytiques et exports globaux.
- `audit` : Journal des opérations importantes.