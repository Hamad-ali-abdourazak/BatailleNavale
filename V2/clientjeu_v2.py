# CLIENT DE JEU - BATAILLE NAVALE VERSION 2
# Basé sur E3170 - Socket non nommé client
# Version 2: PLUSIEURS JOUEURS + Tour de rôle
# Le client ne fait QUE saisir les coordonnées et les transmettre au serveur
# Toute la logique de jeu est côté serveur

import socket
import time

def afficher_aide():
    """Affiche l'aide pour le joueur"""
    print("\n=== AIDE BATAILLE NAVALE ===")
    print("- Entrez les coordonnées sous la forme 'x y' (ex: 3 5)")
    print("- x = ligne, y = colonne")
    print("- Les coordonnées dépendent de la taille du terrain")
    print("- Légende du terrain:")
    print("  . = case non explorée")
    print("  T = case touchée (bateau non coulé)")
    print("  C = case coulée (bateau détruit)")
    print("- Tapez 'aide' pour revoir cette aide")
    print("- Tapez 'quit' pour quitter")
    print("=============================\n")

def main():
    print("=== CLIENT BATAILLE NAVALE - VERSION 2 ===")
    print("Version MULTI-JOUEURS avec tour de rôle")
    print("Connexion au serveur...")
    
    # Création du socket (comme E3170)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        # Connexion au serveur (comme E3170)
        sock.connect(('127.0.0.1', 8000))
        print("Connecté au serveur!")
        
        # Affichage de l'aide
        afficher_aide()
        
        # Réception des messages initiaux du serveur
        try:
            # Premier message: terrain initial
            data = sock.recv(4096)
            message = data.decode()
            print("État initial du jeu:")
            print(message)
            
            # Deuxième message: bienvenue
            data = sock.recv(4096)
            message = data.decode()
            print(message)
        except:
            pass
        
        # Boucle de jeu - Le client ne fait QUE saisir et transmettre
        while True:
            try:
                # Demande de saisie au joueur
                user_input = input("Entrez vos coordonnées (x y) ou 'aide'/'quit': ").strip()
                
                # Gestion des commandes spéciales
                if user_input.lower() == 'quit':
                    print("Au revoir!")
                    break
                elif user_input.lower() == 'aide':
                    afficher_aide()
                    continue
                elif user_input == '':
                    print("Veuillez entrer des coordonnées!")
                    continue
                
                # Validation basique du format
                coords = user_input.split()
                if len(coords) != 2:
                    print("Format invalide! Utilisez 'x y' (ex: 3 5)")
                    continue
                
                try:
                    x, y = int(coords[0]), int(coords[1])
                    # Validation basique (sera validée aussi côté serveur)
                except ValueError:
                    print("Erreur: entrez deux nombres entiers!")
                    continue
                
                # Envoi des coordonnées au serveur (comme E3170: send puis recv)
                sock.send(user_input.encode())
                
                # Réception de la réponse du serveur (comme E3170)
                data = sock.recv(4096)
                if not data:
                    print("Connexion fermée par le serveur.")
                    break
                
                response = data.decode()
                print("\n" + "="*50)
                
                # Traitement de la réponse (traitement côté client pour l'affichage)
                if response.startswith("VICTOIRE"):
                    print("🎉 FÉLICITATIONS! VOUS AVEZ GAGNÉ! 🎉")
                    print(response)
                    print("Partie terminée!")
                    break
                elif response.startswith("COULE"):
                    print("💥 TOUCHÉ-COULÉ! 💥")
                    print(response)
                elif response.startswith("EAU"):
                    print("💧 Coup dans l'eau... 💧")
                    print(response)
                elif response.startswith("DEJA_TIRE"):
                    print("⚠️  Case déjà tirée! ⚠️")
                    print(response)
                elif response.startswith("COORDONNEES_INVALIDES"):
                    print("❌ Coordonnées invalides! ❌")
                    print(response)
                elif response.startswith("FORMAT_INVALIDE"):
                    print("❌ Format invalide! ❌")
                    print(response)
                elif response.startswith("CONNEXION_REFUSEE"):
                    print("❌ Connexion refusée! ❌")
                    print(response)
                    break
                elif response.startswith("SERVEUR_PLEIN"):
                    print("❌ Serveur plein! ❌")
                    print(response)
                    break
                elif response.startswith("PAS_VOTRE_TOUR"):
                    print("⏳ Pas votre tour! ⏳")
                    print(response)
                elif response.startswith("ATTENTE_JOUEURS"):
                    print("⏳ En attente d'autres joueurs... ⏳")
                    print(response)
                elif response.startswith("PARTIE_TERMINEE"):
                    print("🏁 PARTIE TERMINÉE! 🏁")
                    print(response)
                    break
                else:
                    print(response)
                
                print("="*50)
                
            except KeyboardInterrupt:
                print("\n\nDéconnexion...")
                break
            except Exception as e:
                print(f"Erreur: {e}")
                break
    
    except ConnectionRefusedError:
        print("❌ Impossible de se connecter au serveur!")
        print("Vérifiez que le serveur est démarré et écoute sur 127.0.0.1:8000")
    except Exception as e:
        print(f"Erreur de connexion: {e}")
    
    finally:
        sock.close()
        print("Connexion fermée.")

if __name__ == "__main__":
    main()
