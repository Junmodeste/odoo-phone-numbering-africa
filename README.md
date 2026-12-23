# Odoo Phone Numbering Africa (Côte d'Ivoire, Bénin)

[![Odoo 19](https://img.shields.io/badge/Odoo-19.0-714B67)](https://www.odoo.com)
[![tests](https://github.com/Junmodeste/odoo-phone-numbering-africa/actions/workflows/tests.yml/badge.svg)](https://github.com/Junmodeste/odoo-phone-numbering-africa/actions/workflows/tests.yml)
[![License: LGPL-3](https://img.shields.io/badge/License-LGPL--3-blue.svg)](LICENSE)

🇫🇷 [Français](#français) · 🇬🇧 [English](#english)

## Français

Le module `phone_numbering_africa` convertit les anciens numéros de téléphone ivoiriens et béninois à 8 chiffres de vos contacts Odoo vers les plans actuels à 10 chiffres, avec un aperçu avant toute modification.
Il fait aussi accepter par Odoo les numéros béninois actuels (`+229 01 …`), que la bibliothèque téléphonique livrée avec Odoo refuse.

Le module `phone_numbering_africa_crm` ajoute les pistes et opportunités CRM au même assistant. Il s'installe seul quand le CRM est présent.

![Assistant de conversion](phone_numbering_africa/static/description/wizard.jpg)

### Fonctionnement

- **Contacts > Configuration > Convertir les anciens numéros** (administrateurs) : l'analyse liste l'ancien et le nouveau numéro de chaque contact, archivés compris. Rien ne change avant la confirmation ; une ligne retirée laisse son numéro tel quel.
- Un numéro est converti seulement si son pays est certain : indicatif `+225` / `+229` dans le numéro, sinon pays du contact ou de sa société, sinon pays choisi dans l'assistant. Le Togo, le Mali, le Burkina Faso et le Niger utilisent aussi 8 chiffres : sans pays, le numéro est ignoré.
- Les numéros impossibles à convertir (deux numéros dans le même champ, texte, numéros courts ou à valeur ajoutée) sont signalés et restent inchangés.
- **Pistes CRM** : les pistes perdues sont comprises. Sans pays sur la piste, celui de son contact est utilisé. La piste et son contact ont chacun leur ligne : convertir l'un ne modifie jamais l'autre. L'assistant est aussi dans **CRM > Configuration**.
- L'ancien numéro reste visible dans l'historique de la fiche. Relancer l'assistant ne change pas les numéros déjà convertis.
- **Liste noire SMS** : elle est convertie à l'installation, pour qu'un contact désabonné le reste.

### Règles de conversion

| Pays | Date | Règle | Source |
|---|---|---|---|
| Côte d'Ivoire | 31/01/2021 | Mobiles : `01` (Moov), `05` (MTN) ou `07` (Orange) devant l'ancien numéro. Fixes : `21`, `25` ou `27` selon les 3 premiers chiffres | [UIT, annexe 2](https://www.itu.int/dms_pub/itu-t/oth/02/02/T02020000310006PDFE.pdf) |
| Bénin | 30/11/2024 | `01` devant tous les anciens numéros fixes et mobiles | [CIO Mag](https://cio-mag.com/benin-le-plan-de-numerotation-passe-a-10-chiffres-en-novembre-2024/), [libphonenumber](https://github.com/daviddrysdale/python-phonenumbers/blob/v9.0.46/python/phonenumbers/data/region_BJ.py) |

### Limites

- Seuls les contacts, les pistes CRM et la liste noire sont convertis ; les autres modèles (candidats, employés…) ne le sont pas.
- L'assistant voit les contacts et les pistes que l'utilisateur peut voir. En multi-société, activez toutes les sociétés avant l'analyse ; pour les pistes, il faut le droit CRM « Tous les documents » ou « Administrateur ». Les pistes qu'il ne voit pas gardent leur ancien numéro.
- La correction des numéros béninois vaut pour tout le serveur Odoo : si plusieurs bases partagent le même serveur, installez le module sur chacune.
- Faites une sauvegarde avant de convertir : il n'y a pas d'annulation en masse.

### Prérequis

- Odoo 19 (Community ou Enterprise), modules `contacts` et `phone_validation` (fournis avec Odoo)

### Installation

1. Copiez les dossiers `phone_numbering_africa` et `phone_numbering_africa_crm` dans votre chemin d'addons.
2. Redémarrez Odoo et mettez à jour la liste des applications.
3. Installez **Phone Numbering Africa**. Si une version précédente l'était déjà, mettez-la à jour puis installez aussi **Phone Numbering Africa - CRM**.

### Versions supportées

Une branche par version d'Odoo : [`20.0`](https://github.com/Junmodeste/odoo-phone-numbering-africa/tree/20.0), [`19.0`](https://github.com/Junmodeste/odoo-phone-numbering-africa/tree/19.0), [`18.0`](https://github.com/Junmodeste/odoo-phone-numbering-africa/tree/18.0). Cette branche : Odoo 19.

### Licence

[LGPL-3](LICENSE). Le motif des numéros béninois vient de libphonenumber (Apache 2.0).

### Auteur

Koffi Modeste Junior — [@Junmodeste](https://github.com/Junmodeste)

## English

The `phone_numbering_africa` module converts the old 8-digit Ivorian and Beninese phone numbers of your Odoo contacts to the current 10-digit plans, with a preview before anything changes.
It also makes Odoo accept the current Beninese numbers (`+229 01 …`), which the phone library shipped with Odoo refuses.

The `phone_numbering_africa_crm` module adds CRM leads and opportunities to the same wizard. It installs itself when CRM is present.

### Behavior

- **Contacts > Configuration > Convert Old Phone Numbers** (administrators): the analysis lists the old and new number of each contact, archived ones included. Nothing changes until you confirm; removing a line leaves its number as it is.
- A number is converted only when its country is certain: `+225` / `+229` in the number, else the country of the contact or its company, else the country chosen in the wizard. Togo, Mali, Burkina Faso and Niger also use 8 digits: without a country, the number is skipped.
- Numbers that cannot be converted (two numbers in one field, text, short or value-added numbers) are reported and stay unchanged.
- **CRM leads**: lost leads are included. A lead without a country uses the one of its contact. The lead and its contact each have their own line: converting one never changes the other. The wizard is also in **CRM > Configuration**.
- The old number stays visible in the history of the record. Running the wizard again does not change converted numbers.
- **SMS blacklist**: converted on installation, so that an opted-out contact stays opted out.

### Conversion rules

| Country | Date | Rule | Source |
|---|---|---|---|
| Côte d'Ivoire | 2021-01-31 | Mobile: `01` (Moov), `05` (MTN) or `07` (Orange) in front of the old number. Fixed: `21`, `25` or `27` depending on the first 3 digits | [ITU, annex 2](https://www.itu.int/dms_pub/itu-t/oth/02/02/T02020000310006PDFE.pdf) |
| Benin | 2024-11-30 | `01` in front of every old fixed and mobile number | [CIO Mag](https://cio-mag.com/benin-le-plan-de-numerotation-passe-a-10-chiffres-en-novembre-2024/), [libphonenumber](https://github.com/daviddrysdale/python-phonenumbers/blob/v9.0.46/python/phonenumbers/data/region_BJ.py) |

### Limits

- Only contacts, CRM leads and the blacklist are converted; other models (applicants, employees…) are not.
- The wizard sees the contacts and leads that the user can see. With several companies, activate them all before the analysis; for leads, the user needs the CRM right "All Documents" or "Administrator". Leads that the user cannot see keep their old number.
- The fix for Beninese numbers applies to the whole Odoo server: if several databases share it, install the module on each of them.
- Back up before converting: there is no bulk undo.

### Requirements

- Odoo 19 (Community or Enterprise), `contacts` and `phone_validation` modules (shipped with Odoo)

### Installation

1. Copy the `phone_numbering_africa` and `phone_numbering_africa_crm` folders into your addons path.
2. Restart Odoo and update the apps list.
3. Install **Phone Numbering Africa**. If an earlier version was already installed, upgrade it, then install **Phone Numbering Africa - CRM** too.

### Supported versions

One branch per Odoo version: [`20.0`](https://github.com/Junmodeste/odoo-phone-numbering-africa/tree/20.0), [`19.0`](https://github.com/Junmodeste/odoo-phone-numbering-africa/tree/19.0), [`18.0`](https://github.com/Junmodeste/odoo-phone-numbering-africa/tree/18.0). This branch: Odoo 19.

### License

[LGPL-3](LICENSE). The pattern of Beninese numbers comes from libphonenumber (Apache 2.0).

### Author

Koffi Modeste Junior — [@Junmodeste](https://github.com/Junmodeste)
