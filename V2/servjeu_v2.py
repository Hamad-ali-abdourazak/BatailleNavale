# SERVEUR DE JEU - BATAILLE NAVALE VERSION 2
# Basé sur E3170 - Socket non nommé serveur multi-client
# Version 2: PLUSIEURS JOUEURS + Tour de rôle
# Respecte scrupuleusement les instructions du professeur

import socket
import threading
import time
import os

# Variables globales pour le jeu
terrain = []
largeur_terrain = 0
hauteur_terrain = 0
bateaux = []  # Liste des positions des bateaux
cases_touchees = set()  # Cases touchées par les joueurs
cases_coulees = set()   # Cases de bateaux coulés
nb_joueurs_max = 0
joueurs_connectes = 0
joueurs_autorises = False
jeu_termine = False
scores = {}  # Scores par joueur
clients_connectes = {}  # Dictionnaire des connexions clients
# NOUVEAUTÉS VERSION 2 - MULTI-JOUEURS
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

def placer_bateau(x, y):
    """Place un bateau aux coordonnées données"""
    if 0 <= x < hauteur_terrain and 0 <= y < largeur_terrain:
        if terrain[x][y] == ' ':
            terrain[x][y] = 'X'
            bateaux.append((x, y))
            return True
        else:
            print(f"Case ({x},{y}) déjà occupée!")
            return False
    else:
        print(f"Coordonnées ({x},{y}) invalides!")
        return False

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
    """Traite un tir aux coordonnées (x, y) par le joueur addr"""
    global jeu_termine
    
    # VERSION 2: Vérifier si c'est le tour du joueur
    if not est_tour_du_joueur(addr):
        return "PAS_VOTRE_TOUR"
    
    if not (0 <= x < hauteur_terrain and 0 <= y < largeur_terrain):
        return "COORDONNEES_INVALIDES"
    
    if (x, y) in cases_touchees or (x, y) in cases_coulees:
        return "DEJA_TIRE"
    
    if (x, y) in bateaux:
        # Touché/Coulé (pour les bateaux d'une case, c'est toujours coulé)
        cases_touchees.add((x, y))
        cases_coulees.add((x, y))
        terrain[x][y] = 'C'
        
        # Augmenter le score du joueur
        if addr not in scores:
            scores[addr] = 0
        scores[addr] += 1
        
        # Vérifier si tous les bateaux sont coulés
        if len(cases_coulees) == len(bateaux):
            jeu_termine = True
            # VERSION 2: Déterminer le gagnant (celui avec le plus de points)
            gagnant = max(scores.items(), key=lambda x: x[1])
            return f"PARTIE_TERMINEE|{gagnant[0]}|{gagnant[1]}"
        
        # Passer au joueur suivant après un tir réussi
        joueur_suivant()
        return "COULE"
    else:
        # Dans l'eau (pas mémorisé selon les instructions)
        # Passer au joueur suivant après un tir dans l'eau
        joueur_suivant()
        return "EAU"

def configuration_administrateur():
    """Configuration initiale par l'administrateur"""
    global largeur_terrain, hauteur_terrain, nb_joueurs_max, joueurs_autorises
    
    clear_screen()
    print("="*60)
    print("SERVEUR DE BATAILLE NAVALE - VERSION 1")
    print("CONFIGURATION ADMINISTRATEUR")
    print("="*60)
    
    # 1. Déterminer la taille du terrain (RECTANGLE selon les instructions)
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
    
    # 2. Positionner les bateaux
    print(f"\nTerrain RECTANGLE {largeur_terrain}x{hauteur_terrain} créé.")
    print("POSITIONNEMENT DES BATEAUX (Version 1: bateaux d'une case)")
    
    while True:
        try:
            nb_bateaux = int(input("Nombre de bateaux à placer: "))
            if 1 <= nb_bateaux <= min(largeur_terrain, hauteur_terrain):
                break
            else:
                print(f"Entre 1 et {min(largeur_terrain, hauteur_terrain)} bateaux maximum!")
        except ValueError:
            print("Entrez un nombre valide!")
    
    print("\nPlacement des bateaux:")
    for i in range(nb_bateaux):
        while True:
            try:
                print(f"\nBateau {i+1}:")
                x = int(input(f"  Ligne (0 à {hauteur_terrain-1}): "))
                y = int(input(f"  Colonne (0 à {largeur_terrain-1}): "))
                if placer_bateau(x, y):
                    print(f"  Bateau placé en ({x},{y})")
                    break
            except ValueError:
                print("  Entrez des nombres valides!")
    
    # 3. Déterminer le nombre de joueurs (Version 2: PLUSIEURS JOUEURS)
    print(f"\nVersion 2: PLUSIEURS JOUEURS")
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
    
    # 5. Autoriser les connexions
    input(f"\nAppuyez sur ENTRÉE pour autoriser la connexion de {nb_joueurs_max} joueur(s)...")
    joueurs_autorises = True
    print("CONNEXIONS AUTORISÉES - En attente des joueurs...")

# Fonction pour gérer les connexions clients (basée sur E3170)
# Fonction pour gérer les connexions clients (basée sur E3170)
def handle_client(conn, addr):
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
        # Envoyer l'état initial du terrain au joueur
        terrain_msg = f"TERRAIN\n{afficher_terrain_joueur()}"
        conn.send(terrain_msg.encode())
        
        # Envoyer le message de bienvenue
        if partie_commencee:
            tour_msg = "C'est votre tour!" if est_tour_du_joueur(addr) else "Attendez votre tour..."
        else:
            tour_msg = f"En attente de {nb_joueurs_max - joueurs_connectes} joueur(s) supplémentaire(s)..."
        
        welcome_msg = f"BIENVENUE dans la Bataille Navale Version 2!\nTerrain RECTANGLE: {largeur_terrain}x{hauteur_terrain}, Bateaux: {len(bateaux)}\nJoueurs: {joueurs_connectes}/{nb_joueurs_max}\nVotre score: {scores[addr]}\n{tour_msg}\nEntrez vos coordonnées sous la forme 'x y' (ex: 3 5)\n"
        conn.send(welcome_msg.encode())
        
        connected = True
        while connected and not jeu_termine:
            # Réception des données (comme dans E3170)
            data = conn.recv(1024)
            
            # Vérification si les données sont bien reçues
            if not data:
                break
            
            message = data.decode().strip()
            print(f"[{addr}] {message}")
            
            # Traitement du tir
            with verrou_jeu:
                # Vérifier si la partie a commencé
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
                        elif resultat == "COULE":
                            reponse = f"COULE\nTouché-Coulé! Score: {scores[addr]}\nTour suivant...\n"
                            print(f"[ADMIN] Tir en ({x},{y}) : Touché-Coulé! Score joueur {addr}: {scores[addr]}")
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
                        
                        # Ajouter l'état du terrain et info tour à la réponse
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
            
            # Envoi de la réponse (comme dans E3170)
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

# =====  MAIN ========== (basé sur E3170)
def main():
    print("INITIALISATION DU SERVEUR DE BATAILLE NAVALE")
    
    # Configuration par l'administrateur AVANT toute connexion
    configuration_administrateur()
    
    # Définition de l'adresse et du port du serveur (comme E3170)
    HOST = '127.0.0.1'
    PORT = 8000
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        # Liaison du socket à l'adresse et au port du serveur
        sock.bind((HOST, PORT))
        
        # Attente de connexion
        sock.listen()
        
        print(f"[SERVEUR EN ECOUTE] Le serveur écoute à l'adresse {HOST}:{PORT}")
        
        # Boucle pour accepter les connexions clients (comme E3170)
        while True:
            # Acceptation de la connexion
            conn, addr = sock.accept()
            
            # Création d'un thread pour gérer la connexion client (comme E3170)
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()
            print("Création et démarrage d'un thread\n")
            
            # Affichage du nombre de connexions en cours (comme E3170)
            print(f"[CONNEXIONS EN COURS] {threading.active_count() - 1}")
            
    except KeyboardInterrupt:
        print("\n[SERVEUR] Arrêt du serveur...")
    except Exception as e:
        print(f"[ERREUR SERVEUR] {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    main()
