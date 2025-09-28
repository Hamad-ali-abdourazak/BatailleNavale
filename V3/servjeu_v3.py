# SERVEUR DE JEU - BATAILLE NAVALE VERSION 3

import socket
import threading
import time
import os

# Variables globales pour le jeu
terrain = []
largeur_terrain = 0
hauteur_terrain = 0
bateaux = []  # Liste des bateaux avec leur taille et positions
cases_touchees = set()  # Cases touchées par les joueurs
cases_coulees = set()   # Cases de bateaux coulés
nb_joueurs_max = 0
joueurs_connectes = 0
joueurs_autorises = False
jeu_termine = False
scores = {}  # Scores par joueur
clients_connectes = {}  # Dictionnaire des connexions clients
# NOUVEAUTÉS VERSION 2 & 3 - MULTI-JOUEURS
liste_joueurs = []  # Liste ordonnée des joueurs (pour tour de rôle)
joueur_actuel = 0  # Index du joueur dont c'est le tour
partie_commencee = False  # La partie commence quand tous les joueurs sont connectés
verrou_jeu = threading.Lock()  # Pour la synchronisation

def clear_screen():
    """Efface l'écran"""
    os.system('cls' if os.name == 'nt' else 'clear')

def afficher_terrain_admin():
    """Affiche le terrain côté administrateur (tous les bateaux visibles)"""
    print("\n" + "="*50)
    print("TERRAIN ADMINISTRATEUR - TEMPS RÉEL")
    print("="*50)
    
    # En-tête
    print("    ", end="")
    for j in range(largeur_terrain):
        print(f"{j:^3}", end="")
    print()
    
    # Lignes
    for i in range(hauteur_terrain):
        print(f"{i:2}  ", end="")
        for j in range(largeur_terrain):
            print(f"{terrain[i][j]:^3}", end="")
        print()
    
    print("="*50)

def afficher_terrain_joueur():
    """Retourne l'état du terrain visible par le joueur"""
    terrain_joueur = []
    terrain_joueur.append("    ")
    for j in range(largeur_terrain):
        terrain_joueur.append(f"{j:^3}")
    terrain_joueur.append("\n")
    
    for i in range(hauteur_terrain):
        terrain_joueur.append(f"{i:2}  ")
        for j in range(largeur_terrain):
            if (i, j) in cases_coulees:
                terrain_joueur.append(f"{'C':^3}")
            elif (i, j) in cases_touchees:
                terrain_joueur.append(f"{'T':^3}")
            else:
                terrain_joueur.append(f"{'.':^3}")
        terrain_joueur.append("\n")
    
    return "".join(terrain_joueur)

def initialiser_terrain():
    """Initialise le terrain vide"""
    global terrain
    terrain = [[' ' for _ in range(largeur_terrain)] for _ in range(hauteur_terrain)]

def placer_bateau(x, y, taille):
    """Place un bateau de la taille donnée horizontalement à partir de (x,y) - VERSION 3"""
    if not (0 <= x < hauteur_terrain and 0 <= y < largeur_terrain):
        print(f"Coordonnées ({x},{y}) invalides!")
        return False
    
    # Vérifier si le bateau dépasse le terrain
    if y + taille > largeur_terrain:
        print(f"Bateau de {taille} cases dépasse le terrain!")
        return False
    
    # Vérifier les collisions
    for c in range(y, y + taille):
        if terrain[x][c] != ' ':
            print(f"Case ({x},{c}) déjà occupée!")
            return False
    
    # Placer le bateau
    positions = []
    for c in range(y, y + taille):
        terrain[x][c] = 'X'
        positions.append((x, c))
    
    # Enregistrer le bateau avec sa taille et positions
    bateaux.append({
        'taille': taille,
        'positions': positions,
        'cases_touchees': []
    })
    
    return True

def trouver_bateau(x, y):
    """Trouve le bateau qui contient la case (x,y)"""
    for bateau in bateaux:
        if (x, y) in bateau['positions']:
            return bateau
    return None

def afficher_scores():
    """Affiche le classement des joueurs"""
    if not scores:
        return
    
    print("\n" + "="*30)
    print("CLASSEMENT DES JOUEURS")
    print("="*30)
    scores_tries = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    for i, (addr, score) in enumerate(scores_tries, 1):
        print(f"{i}. Joueur {addr}: {score} points")
    print("="*30)

def joueur_suivant():
    """Passe au joueur suivant dans le tour de rôle"""
    global joueur_actuel
    if liste_joueurs:
        joueur_actuel = (joueur_actuel + 1) % len(liste_joueurs)
        addr_actuel = liste_joueurs[joueur_actuel]
        print(f"[ADMIN] C'est maintenant au tour du joueur {addr_actuel}")
        afficher_scores()

def est_tour_du_joueur(addr):
    """Vérifie si c'est le tour du joueur donné"""
    if not partie_commencee or not liste_joueurs:
        return False
    return liste_joueurs[joueur_actuel] == addr

def traiter_tir(x, y, addr):
    """Traite un tir aux coordonnées (x, y) par le joueur addr - VERSION 3 avec logique T/C"""
    global jeu_termine
    
    # Vérifier si c'est le tour du joueur
    if not est_tour_du_joueur(addr):
        return "PAS_VOTRE_TOUR"
    
    if not (0 <= x < hauteur_terrain and 0 <= y < largeur_terrain):
        return "COORDONNEES_INVALIDES"
    
    if (x, y) in cases_touchees or (x, y) in cases_coulees:
        return "DEJA_TIRE"
    
    # Chercher si on touche un bateau
    bateau = trouver_bateau(x, y)
    
    if bateau:
        # Touché !
        cases_touchees.add((x, y))
        bateau['cases_touchees'].append((x, y))
        
        # Vérifier si le bateau est coulé (toutes ses cases touchées)
        if len(bateau['cases_touchees']) == bateau['taille']:
            # Bateau coulé ! Marquer toutes ses cases comme coulées
            for pos in bateau['positions']:
                cases_coulees.add(pos)
                terrain[pos[0]][pos[1]] = 'C'
            
            # Augmenter le score (plus de points pour coulé)
            if addr not in scores:
                scores[addr] = 0
            scores[addr] += 1
            
            # Vérifier si tous les bateaux sont coulés
            if len(cases_coulees) == sum(len(b['positions']) for b in bateaux):
                jeu_termine = True
                gagnant = max(scores.items(), key=lambda x: x[1])
                return f"PARTIE_TERMINEE|{gagnant[0]}|{gagnant[1]}"
            
            joueur_suivant()
            return "COULE"
        else:
            # Bateau touché mais pas coulé
            terrain[x][y] = 'T'
            if addr not in scores:
                scores[addr] = 0
            scores[addr] += 1  # Point pour touché
            
            joueur_suivant()
            return "TOUCHE"
    else:
        # Dans l'eau
        joueur_suivant()
        return "EAU"

def configuration_administrateur():
    """Configuration initiale par l'administrateur - VERSION 3"""
    global largeur_terrain, hauteur_terrain, nb_joueurs_max, joueurs_autorises
    
    clear_screen()
    print("="*60)
    print("SERVEUR DE BATAILLE NAVALE - VERSION 3")
    print("CONFIGURATION ADMINISTRATEUR")
    print("Bateaux: 1 case, 2 cases, 3 cases (au moins un de chaque)")
    print("="*60)
    
    # 1. Déterminer la taille du terrain
    while True:
        try:
            largeur_terrain = int(input("Largeur du terrain (colonnes, ex: 10): "))
            if 5 <= largeur_terrain <= 20:
                break
            else:
                print("Largeur entre 5 et 20 seulement!")
        except ValueError:
            print("Entrez un nombre valide!")
    
    while True:
        try:
            hauteur_terrain = int(input("Hauteur du terrain (lignes, ex: 8): "))
            if 5 <= hauteur_terrain <= 20:
                break
            else:
                print("Hauteur entre 5 et 20 seulement!")
        except ValueError:
            print("Entrez un nombre valide!")
    
    initialiser_terrain()
    
    # 2. Positionner les bateaux (VERSION 3: différentes tailles)
    print(f"\nTerrain {largeur_terrain}x{hauteur_terrain} créé.")
    print("POSITIONNEMENT DES BATEAUX - VERSION 3")
    print("Au moins un bateau de chaque type (1, 2, 3 cases) requis")
    
    # Demander le nombre de bateaux (comme dans V2)
    while True:
        try:
            nb_bateaux = int(input("Nombre de bateaux à placer (minimum 3): "))
            if nb_bateaux >= 3:
                break
            else:
                print("Minimum 3 bateaux (au moins un de chaque type)!")
        except ValueError:
            print("Entrez un nombre valide!")
    
    types_places = []  # Pour vérifier qu'on a au moins un de chaque
    
    print(f"\nPlacement de {nb_bateaux} bateaux:")
    for i in range(nb_bateaux):
        print(f"\nBateau {i+1}/{nb_bateaux}:")
        print(f"Bateaux placés: {len(bateaux)}")
        print(f"Types requis restants: {[t for t in [1,2,3] if t not in types_places]}")
        
        while True:
            try:
                # Suggestion intelligente du type manquant
                types_manquants = [t for t in [1,2,3] if t not in types_places]
                if types_manquants and i < 3:
                    suggestion = f" (suggéré: {types_manquants[0]} pour respecter contrainte)"
                else:
                    suggestion = ""
                
                taille = int(input(f"Taille du bateau (1, 2 ou 3){suggestion}: "))
                if taille not in [1, 2, 3]:
                    print("Taille invalide! Choisir 1, 2 ou 3")
                    continue
                
                x = int(input(f"Ligne de départ (0 à {hauteur_terrain-1}): "))
                y = int(input(f"Colonne de départ (0 à {largeur_terrain-1}): "))
                
                if placer_bateau(x, y, taille):
                    print(f"Bateau de {taille} case(s) placé avec succès!")
                    if taille not in types_places:
                        types_places.append(taille)
                    afficher_terrain_admin()
                    break
            except ValueError:
                print("Entrez des nombres valides!")
    
    # Vérification finale des contraintes
    types_manquants = [t for t in [1,2,3] if t not in types_places]
    if types_manquants:
        print(f"\n⚠️ ATTENTION: Types manquants: {types_manquants}")
        print("Les contraintes ne sont pas respectées, mais on continue...")
    
    # 3. Déterminer le nombre de joueurs
    print(f"\nVersion 3: PLUSIEURS JOUEURS")
    while True:
        try:
            nb_joueurs_max = int(input("Nombre de joueurs (2 à 6): "))
            if 2 <= nb_joueurs_max <= 6:
                break
            else:
                print("Entre 2 et 6 joueurs seulement!")
        except ValueError:
            print("Entrez un nombre valide!")
    
    # 4. Afficher le terrain final
    print("\nTERRAIN FINAL AVEC BATEAUX:")
    afficher_terrain_admin()
    print(f"Total: {len(bateaux)} bateaux, {sum(b['taille'] for b in bateaux)} cases")
    
    # 5. Autoriser les connexions
    input(f"\nAppuyez sur ENTRÉE pour autoriser la connexion de {nb_joueurs_max} joueur(s)...")
    joueurs_autorises = True
    print("CONNEXIONS AUTORISÉES - En attente des joueurs...")

def handle_client(conn, addr):
    """Gère les connexions clients - identique à V2 avec logique T/C"""
    global joueurs_connectes, jeu_termine, partie_commencee
    
    print(f"[SERVEUR : CONNEXION NOUVEAU CLIENT] {addr} connecté.")
    
    with verrou_jeu:
        if not joueurs_autorises:
            conn.send("CONNEXION_REFUSEE\nL'administrateur n'a pas encore autorisé les connexions.".encode())
            conn.close()
            return
        
        if joueurs_connectes >= nb_joueurs_max:
            conn.send("SERVEUR_PLEIN\nNombre maximum de joueurs atteint.".encode())
            conn.close()
            return
        
        joueurs_connectes += 1
        clients_connectes[addr] = conn
        scores[addr] = 0
        liste_joueurs.append(addr)
        
        print(f"[ADMIN] Joueur {addr} ajouté. {joueurs_connectes}/{nb_joueurs_max} joueurs connectés.")
        
        # Démarrer la partie quand tous les joueurs sont connectés
        if joueurs_connectes == nb_joueurs_max and not partie_commencee:
            partie_commencee = True
            print(f"[ADMIN] PARTIE COMMENCEE! C'est au tour du joueur {liste_joueurs[joueur_actuel]}")
            afficher_scores()
    
    try:
        # Envoyer l'état initial
        terrain_msg = f"TERRAIN\n{afficher_terrain_joueur()}"
        conn.send(terrain_msg.encode())
        
        if partie_commencee:
            tour_msg = "C'est votre tour!" if est_tour_du_joueur(addr) else "Attendez votre tour..."
        else:
            tour_msg = f"En attente de {nb_joueurs_max - joueurs_connectes} joueur(s) supplémentaire(s)..."
        
        total_cases = sum(b['taille'] for b in bateaux)
        welcome_msg = f"BIENVENUE dans la Bataille Navale Version 3!\nTerrain: {largeur_terrain}x{hauteur_terrain}, Bateaux: {len(bateaux)} ({total_cases} cases)\nTypes: 1, 2, 3 cases avec logique T/C\nJoueurs: {joueurs_connectes}/{nb_joueurs_max}\nVotre score: {scores[addr]}\n{tour_msg}\nEntrez vos coordonnées sous la forme 'x y' (ex: 3 5)\n"
        conn.send(welcome_msg.encode())
        
        connected = True
        while connected and not jeu_termine:
            data = conn.recv(1024)
            if not data:
                break
            
            message = data.decode().strip()
            print(f"[{addr}] {message}")
            
            with verrou_jeu:
                if not partie_commencee:
                    reponse = f"ATTENTE_JOUEURS\nEn attente de {nb_joueurs_max - joueurs_connectes} joueur(s) supplémentaire(s)...\n"
                    reponse += f"TERRAIN\n{afficher_terrain_joueur()}"
                    conn.send(reponse.encode())
                    continue
                
                try:
                    coords = message.split()
                    if len(coords) != 2:
                        reponse = "FORMAT_INVALIDE\nFormat attendu: 'x y' (ex: 3 5)\n"
                    else:
                        x, y = int(coords[0]), int(coords[1])
                        resultat = traiter_tir(x, y, addr)
                        
                        if resultat == "PAS_VOTRE_TOUR":
                            reponse = "PAS_VOTRE_TOUR\nCe n'est pas votre tour! Attendez...\n"
                        elif resultat == "COORDONNEES_INVALIDES":
                            reponse = f"COORDONNEES_INVALIDES\nCoordonnées invalides! Lignes: 0-{hauteur_terrain-1}, Colonnes: 0-{largeur_terrain-1}\n"
                        elif resultat == "DEJA_TIRE":
                            reponse = "DEJA_TIRE\nVous avez déjà tiré sur cette case!\n"
                        elif resultat == "EAU":
                            reponse = "EAU\nCoup dans l'eau! Tour suivant...\n"
                            print(f"[ADMIN] Tir en ({x},{y}) : Coup dans l'eau par {addr}")
                        elif resultat == "TOUCHE":
                            reponse = f"TOUCHE\nTouché! Bateau endommagé. Score: {scores[addr]}\nTour suivant...\n"
                            print(f"[ADMIN] Tir en ({x},{y}) : Touché! Score joueur {addr}: {scores[addr]}")
                            afficher_terrain_admin()
                        elif resultat == "COULE":
                            reponse = f"COULE\nTouché-Coulé! Bateau détruit. Score: {scores[addr]}\nTour suivant...\n"
                            print(f"[ADMIN] Tir en ({x},{y}) : Bateau coulé! Score joueur {addr}: {scores[addr]}")
                            afficher_terrain_admin()
                        elif resultat.startswith("PARTIE_TERMINEE"):
                            _, gagnant_addr, gagnant_score = resultat.split("|")
                            if addr == gagnant_addr:
                                reponse = f"VICTOIRE\nFélicitations! Vous êtes le GAGNANT avec {gagnant_score} points!\n"
                            else:
                                reponse = f"PARTIE_TERMINEE\nPartie terminée! Gagnant: {gagnant_addr} avec {gagnant_score} points.\nVotre score: {scores[addr]}\n"
                            print(f"[ADMIN] PARTIE TERMINEE! Gagnant: {gagnant_addr} avec {gagnant_score} points")
                            afficher_terrain_admin()
                            afficher_scores()
                            connected = False
                        
                        # Ajouter info tour et terrain
                        if partie_commencee and not jeu_termine:
                            tour_info = f"Tour du joueur: {liste_joueurs[joueur_actuel]}\n"
                            if est_tour_du_joueur(addr):
                                tour_info += "C'est votre tour!\n"
                            else:
                                tour_info += "Attendez votre tour...\n"
                            reponse += tour_info
                        
                        reponse += f"TERRAIN\n{afficher_terrain_joueur()}"
                        
                except ValueError:
                    reponse = "FORMAT_INVALIDE\nErreur: entrez deux nombres entiers (ex: 3 5)\n"
            
            conn.send(reponse.encode())
    
    except Exception as e:
        print(f"[ERREUR] Erreur avec le client {addr}: {e}")
    
    finally:
        with verrou_jeu:
            if addr in clients_connectes:
                del clients_connectes[addr]
            joueurs_connectes -= 1
        conn.close()
        print(f"[SERVEUR] Client {addr} déconnecté. Joueurs connectés: {joueurs_connectes}")

def main():
    print("INITIALISATION DU SERVEUR DE BATAILLE NAVALE - VERSION 3")
    
    # Configuration par l'administrateur
    configuration_administrateur()
    
    # Serveur E3170 - Port différent de V2 pour éviter les conflits
    HOST = '0.0.0.0'  # Accepter connexions depuis toutes les interfaces (VM → Windows)
    PORT = 8003
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        sock.bind((HOST, PORT))
        sock.listen()
        
        print(f"[SERVEUR EN ECOUTE] Le serveur écoute à l'adresse {HOST}:{PORT}")
        
        while True:
            conn, addr = sock.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()
            print("Création et démarrage d'un thread\n")
            print(f"[CONNEXIONS EN COURS] {threading.active_count() - 1}")
            
    except KeyboardInterrupt:
        print("\n[SERVEUR] Arrêt du serveur...")
    except Exception as e:
        print(f"[ERREUR SERVEUR] {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    main()