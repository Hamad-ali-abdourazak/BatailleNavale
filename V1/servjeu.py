# SERVEUR DE JEU - BATAILLE NAVALE VERSION 1
# Basé sur E3170 - Socket non nommé serveur multi-client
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

def traiter_tir(x, y, addr):
    """Traite un tir aux coordonnées (x, y) par le joueur addr"""
    global jeu_termine
    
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
            return "COULE_ET_GAGNE"
        
        return "COULE"
    else:
        # Dans l'eau (pas mémorisé selon les instructions)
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
    
    # 3. Déterminer le nombre de joueurs (Version 1: 1 seul)
    print(f"\nVersion 1: UN SEUL JOUEUR")
    nb_joueurs_max = 1
    
    # 4. Afficher le terrain final
    print("\nTERRAIN FINAL AVEC BATEAUX:")
    afficher_terrain_admin()
    
    # 5. Autoriser les connexions
    input(f"\nAppuyez sur ENTRÉE pour autoriser la connexion de {nb_joueurs_max} joueur(s)...")
    joueurs_autorises = True
    print("CONNEXIONS AUTORISÉES - En attente des joueurs...")

# Fonction pour gérer les connexions clients (basée sur E3170)
def handle_client(conn, addr):
    global joueurs_connectes, jeu_termine
    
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
    
    try:
        # Envoyer l'état initial du terrain au joueur
        terrain_msg = f"TERRAIN\n{afficher_terrain_joueur()}"
        conn.send(terrain_msg.encode())
        
        # Envoyer le message de bienvenue
        welcome_msg = f"BIENVENUE dans la Bataille Navale Version 1!\nTerrain RECTANGLE: {largeur_terrain}x{hauteur_terrain}, Bateaux: {len(bateaux)}\nVotre score: {scores[addr]}\nEntrez vos coordonnées sous la forme 'x y' (ex: 3 5)\n"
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
                try:
                    coords = message.split()
                    if len(coords) != 2:
                        reponse = "FORMAT_INVALIDE\nFormat attendu: 'x y' (ex: 3 5)\n"
                    else:
                        x, y = int(coords[0]), int(coords[1])
                        resultat = traiter_tir(x, y, addr)
                        
                        if resultat == "COORDONNEES_INVALIDES":
                            reponse = f"COORDONNEES_INVALIDES\nCoordonnées invalides! Lignes: 0-{hauteur_terrain-1}, Colonnes: 0-{largeur_terrain-1}\n"
                        elif resultat == "DEJA_TIRE":
                            reponse = "DEJA_TIRE\nVous avez déjà tiré sur cette case!\n"
                        elif resultat == "EAU":
                            reponse = "EAU\nCoup dans l'eau!\n"
                            print(f"[ADMIN] Tir en ({x},{y}) : Coup dans l'eau")
                        elif resultat == "COULE":
                            reponse = f"COULE\nTouché-Coulé! Score: {scores[addr]}\n"
                            print(f"[ADMIN] Tir en ({x},{y}) : Touché-Coulé! Score joueur: {scores[addr]}")
                            afficher_terrain_admin()
                        elif resultat == "COULE_ET_GAGNE":
                            reponse = f"VICTOIRE\nFélicitations! Tous les bateaux sont coulés! Score final: {scores[addr]}\n"
                            print(f"[ADMIN] PARTIE TERMINEE! Le joueur a gagné avec un score de {scores[addr]}")
                            afficher_terrain_admin()
                            connected = False
                        
                        # Ajouter l'état du terrain à la réponse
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
