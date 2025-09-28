# 🚢 Bataille Navale - Projet E3170

## Description
Implémentation de 3 versions de bataille navale en Python avec architecture socket/threading conforme aux spécifications E3170.

## 🎯 Versions

### Version 1 - Single Player
- **Joueurs :** 1 seul joueur
- **Bateaux :** 1 case uniquement
- **Logique :** Touché = Coulé immédiatement

### Version 2 - Multi-Player 
- **Joueurs :** 2 à 6 joueurs simultanés
- **Tour de rôle :** Chaque joueur joue à son tour
- **Bateaux :** 1 case uniquement
- **Scores :** Individuels avec affichage temps réel

### Version 3 - Multi-Player Avancé
- **Joueurs :** 2 à 6 joueurs simultanés
- **Bateaux :** 1, 2 et 3 cases (au moins un de chaque type)
- **Logique T/C :** 
  - T = Touché (bateau partiellement endommagé)
  - C = Coulé (bateau complètement détruit)
- **Progressive :** Destruction progressive des bateaux multi-cases

## 🚀 Utilisation

### Version 1
```bash
# Terminal 1 : Serveur
python V1/servjeu.py

# Terminal 2 : Client
python V1/clientjeu.py
```

### Version 2
```bash
# Terminal 1 : Serveur
python V2/servjeu_v2.py

# Terminaux 2, 3, etc. : Clients (autant que de joueurs)
python V2/clientjeu_v2.py
```

### Version 3
```bash
# Terminal 1 : Serveur  
python V3/servjeu_v3.py

# Terminaux 2, 3, etc. : Clients
python V3/clientjeu_v3.py
```

## ⚙️ Architecture Technique

### Conformité E3170
- ✅ **Socket TCP/IP non nommé** (AF_INET + SOCK_STREAM)
- ✅ **Une seule socket serveur** pour tous les clients
- ✅ **Threading :** 1 thread par client connecté
- ✅ **Synchronisation :** threading.Lock() pour variables partagées
- ✅ **Logique côté serveur :** Client ne fait que saisir/transmettre

### Configuration Admin
- Configuration terrain (taille, bateaux, joueurs) **AVANT** connexions
- Placement manuel des bateaux par l'administrateur
- Autorisation explicite des connexions
- Affichage temps réel côté admin (tous les bateaux visibles)

### Interface Joueurs
- Terrain vierge initial (seules les cases touchées/coulées visibles)
- Légende : `.` (inexploré), `T` (touché), `C` (coulé)
- Saisie coordonnées format "x y"
- Messages de retour : EAU, TOUCHÉ, COULÉ, VICTOIRE

## 🏆 Fonctionnalités

### Système de Scores
- 1 point par case de bateau touchée (première fois)
- Affichage temps réel des scores
- Gagnant = joueur avec le plus de points

### Gestion Erreurs
- Validation coordonnées (limites terrain)
- Détection cases déjà tirées
- Format saisie vérifié
- Gestion déconnexions clients

### Tour de Rôle (V2/V3)
- Rotation automatique entre joueurs
- Contrôle serveur des tours
- Messages "C'est votre tour" / "Attendez votre tour"

## 🔧 Prérequis
- Python 3.x
- Modules standard : `socket`, `threading`, `time`, `os`
- Réseau local ou localhost

## 📝 Notes de Développement
- Développé selon les spécifications strictes du cours E3170
- Respecte l'architecture socket/threading imposée
- Compatible Windows et Linux
- Code documenté et commenté

## 👨‍💻 Auteur
**Hamad Ali Abdourazak** - ESIEE Paris 2025
Cours Programmation Réseaux ING4

---
*Projet conforme aux exigences E3170 - Aucune architecture alternative utilisée*