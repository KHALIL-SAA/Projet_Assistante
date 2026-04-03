"""
Interface graphique principale de l'assistant de création vidéo
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import json
import os
import threading
from pathlib import Path

from src.voice_generator import VoiceGenerator
from src.image_generator import ImageGenerator
from src.video_ai_generator import VideoAIGenerator
from src.video_editor import VideoEditor
from src.script_manager import ScriptManager
from src.youtube_uploader import YouTubeUploader


class VideoCreatorGUI:
    def __init__(self, root):
        """
        Initialise l'interface graphique
        
        Args:
            root: Fenêtre principale tkinter
        """
        self.root = root
        self.root.title("Assistant Automatisé - Création Vidéos TikTok/YouTube")
        self.root.geometry("900x700")
        
        # Configuration
        self.config = self.load_config()
        
        # Modules
        self.voice_gen = None
        self.image_gen = None
        self.video_ai_gen = VideoAIGenerator(api_key=self.config.get('luma_api_key', None))
        self.video_editor = VideoEditor(self.config.get('output_folder', 'output_videos'))
        self.script_manager = ScriptManager(self.config.get('scripts_folder', 'TikTok-Horror-Series/Scripts'))
        self.youtube_uploader = YouTubeUploader()
        
        # Variables
        self.is_processing = False
        
        # Créer l'interface
        self.create_widgets()
        
        # Charger la progression
        self.update_progress_display()
    
    def load_config(self):
        """Charge la configuration depuis config.json"""
        if os.path.exists('config.json'):
            with open('config.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def save_config(self):
        """Sauvegarde la configuration"""
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4)
    
    def create_widgets(self):
        """Crée tous les widgets de l'interface"""
        
        # ===== FRAME DE CONFIGURATION =====
        config_frame = ttk.LabelFrame(self.root, text="Configuration API", padding=10)
        config_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # ElevenLabs API
        ttk.Label(config_frame, text="ElevenLabs API Key:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.elevenlabs_entry = ttk.Entry(config_frame, width=50, show="*")
        self.elevenlabs_entry.grid(row=0, column=1, padx=5, pady=2)
        self.elevenlabs_entry.insert(0, self.config.get('elevenlabs_api_key', ''))
        
        # Note: Images anime générées par IA (gratuit)
        ttk.Label(config_frame, text="Images: IA Anime (génération automatique)", 
                 font=('Arial', 9, 'italic')).grid(row=1, column=0, columnspan=2, pady=2)
        
        # Bouton de sauvegarde config
        ttk.Button(config_frame, text="Sauvegarder Configuration", 
                  command=self.save_api_keys).grid(row=2, column=0, columnspan=2, pady=5)
        
        # ===== FRAME DE PROGRESSION =====
        progress_frame = ttk.LabelFrame(self.root, text="Progression", padding=10)
        progress_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="Chargement...", font=('Arial', 12))
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(progress_frame, length=800, mode='determinate')
        self.progress_bar.pack(pady=5)
        
        # ===== FRAME PRINCIPALE =====
        main_frame = ttk.LabelFrame(self.root, text="Création de Vidéo", padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Boutons principaux
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.create_video_btn = ttk.Button(
            button_frame, 
            text="🎬 Créer Vidéo du Jour",
            command=self.create_daily_video,
            style='Accent.TButton'
        )
        self.create_video_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="📊 Voir Script Actuel",
            command=self.show_current_script
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="🔄 Réinitialiser Progression",
            command=self.reset_progress
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="📤 Upload YouTube",
            command=self.upload_to_youtube
        ).pack(side=tk.LEFT, padx=5)
        
        # Zone de log
        log_label = ttk.Label(main_frame, text="Logs:", font=('Arial', 10, 'bold'))
        log_label.pack(anchor=tk.W, pady=(10, 5))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=20, width=100)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # ===== FRAME DES OPTIONS =====
        options_frame = ttk.LabelFrame(self.root, text="Options", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.auto_upload_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            options_frame,
            text="Upload automatique sur YouTube",
            variable=self.auto_upload_var
        ).pack(side=tk.LEFT, padx=5)
        
        self.add_music_var = tk.BooleanVar(value=self.config.get('background_music', True))
        ttk.Checkbutton(
            options_frame,
            text="Ajouter musique de fond",
            variable=self.add_music_var
        ).pack(side=tk.LEFT, padx=5)
    
    def log(self, message):
        """Ajoute un message au log"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def save_api_keys(self):
        """Sauvegarde les clés API dans la configuration"""
        self.config['elevenlabs_api_key'] = self.elevenlabs_entry.get()
        self.save_config()
        messagebox.showinfo("Configuration", "Clé API sauvegardée avec succès!")
        self.log("✅ Configuration sauvegardée")
    
    def update_progress_display(self):
        """Met à jour l'affichage de la progression"""
        progress = self.script_manager.get_progress()
        
        self.progress_label.config(
            text=f"Scripts complétés: {progress['completed']}/{progress['total']} "
                 f"({progress['percentage']:.1f}%)"
        )
        
        self.progress_bar['value'] = progress['percentage']
        self.progress_bar['maximum'] = 100
    
    def show_current_script(self):
        """Affiche le script actuel dans une nouvelle fenêtre"""
        script_path, content = self.script_manager.get_next_script()
        
        if not content:
            messagebox.showinfo("Script", "Aucun script disponible ou tous les scripts sont terminés!")
            return
        
        # Créer une nouvelle fenêtre
        script_window = tk.Toplevel(self.root)
        script_window.title(f"Script: {os.path.basename(script_path)}")
        script_window.geometry("600x400")
        
        # Zone de texte avec scrollbar
        text_widget = scrolledtext.ScrolledText(script_window, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, content)
        text_widget.config(state=tk.DISABLED)
    
    def reset_progress(self):
        """Réinitialise la progression"""
        if messagebox.askyesno("Réinitialiser", 
                               "Êtes-vous sûr de vouloir réinitialiser la progression?"):
            self.script_manager.reset_progress()
            self.update_progress_display()
            self.log("🔄 Progression réinitialisée")
    
    def create_daily_video(self):
        """Crée la vidéo du jour (fonction principale)"""
        if self.is_processing:
            messagebox.showwarning("En cours", "Une vidéo est déjà en cours de création!")
            return
        
        # Vérifier la clé API ElevenLabs
        if not self.elevenlabs_entry.get():
            messagebox.showerror("Configuration", 
                               "Veuillez configurer votre clé API ElevenLabs!")
            return
        
        # Lancer la création dans un thread séparé
        thread = threading.Thread(target=self._create_video_thread)
        thread.daemon = True
        thread.start()
    
    def _create_video_thread(self):
        """Thread de création de vidéo"""
        self.is_processing = True
        self.create_video_btn.config(state=tk.DISABLED)
        
        try:
            self.log("=" * 80)
            self.log("🚀 DÉMARRAGE DE LA CRÉATION DE VIDÉO")
            self.log("=" * 80)
            
            # 1. Récupérer le script
            self.log("\n📜 Étape 1/5: Chargement du script...")
            script_path, script_content = self.script_manager.get_next_script()
            
            if not script_content:
                self.log("❌ Aucun script disponible!")
                messagebox.showinfo("Terminé", "Tous les scripts ont été traités!")
                return
            
            script_name = os.path.basename(script_path).replace('.txt', '')
            self.log(f"✅ Script chargé: {script_name}")
            
            # 2. Générer la voix
            self.log("\n🎤 Étape 2/5: Génération de la voix...")
            self.voice_gen = VoiceGenerator(
                self.elevenlabs_entry.get(),
                self.config.get('voice_id', '21m00Tcm4TlvDq8ikWAM')
            )
            
            audio_path = os.path.join('temp', f"{script_name}_audio.mp3")
            os.makedirs('temp', exist_ok=True)
            
            if self.voice_gen.generate_voice(script_content, audio_path):
                self.log("✅ Voix générée avec succès!")
            else:
                self.log("❌ Erreur lors de la génération de la voix")
                return
            
            # 3. Générer les vidéos animées
            self.log("\n🎬 Étape 3/5: Génération des clips vidéo animés...")
            
            prompts = self.script_manager.extract_image_prompts(script_content)
            self.log(f"Génération de {len(prompts)} clips animés (5 paires de 2 scènes)...")
            self.log("⏳ Cela peut prendre plusieurs minutes...")
            
            videos_folder = os.path.join('temp', script_name + '_videos')
            os.makedirs(videos_folder, exist_ok=True)
            
            # Calculer la durée approximative par clip
            from moviepy import AudioFileClip
            audio_clip = AudioFileClip(audio_path)
            total_duration = audio_clip.duration
            audio_clip.close()
            duration_per_clip = total_duration / len(prompts)
            
            video_clips = self.video_ai_gen.generate_multiple_videos(
                prompts, 
                videos_folder, 
                duration_per_video=duration_per_clip
            )
            
            if len(video_clips) > 0:
                self.log(f"✅ {len(video_clips)} clips vidéo animés générés!")
            else:
                self.log("❌ Erreur lors de la génération des vidéos")
                return
            
            # 4. Créer la vidéo finale
            self.log("\n🎬 Étape 4/5: Assemblage des clips vidéo...")
            output_path = os.path.join(
                self.config.get('output_folder', 'output_videos'),
                f"{script_name}.mp4"
            )
            
            if self.video_editor.create_video_from_clips(
                video_clips, audio_path, output_path
            ):
                self.log(f"✅ Vidéo finale créée: {output_path}")
            else:
                self.log("❌ Erreur lors de l'assemblage de la vidéo")
                return
            
            # 5. Marquer comme complété
            self.log("\n✅ Étape 5/5: Finalisation...")
            self.script_manager.mark_script_completed()
            self.update_progress_display()
            
            self.log("\n" + "=" * 80)
            self.log("🎉 VIDÉO CRÉÉE AVEC SUCCÈS!")
            self.log(f"📁 Fichier: {output_path}")
            self.log("=" * 80)
            
            # Upload automatique si activé
            if self.auto_upload_var.get():
                self.log("\n📤 Upload automatique sur YouTube...")
                self._upload_video(output_path, script_name)
            
            messagebox.showinfo("Succès", f"Vidéo créée avec succès!\n\n{output_path}")
            
        except Exception as e:
            self.log(f"\n❌ ERREUR: {str(e)}")
            messagebox.showerror("Erreur", f"Une erreur est survenue:\n{str(e)}")
        
        finally:
            self.is_processing = False
            self.create_video_btn.config(state=tk.NORMAL)
    
    def upload_to_youtube(self):
        """Upload manuel sur YouTube"""
        # Sélectionner un fichier vidéo
        video_path = filedialog.askopenfilename(
            title="Sélectionner une vidéo",
            filetypes=[("Vidéos MP4", "*.mp4"), ("Tous les fichiers", "*.*")]
        )
        
        if not video_path:
            return
        
        video_name = os.path.basename(video_path).replace('.mp4', '')
        self._upload_video(video_path, video_name)
    
    def _upload_video(self, video_path, video_name):
        """Upload une vidéo sur YouTube"""
        try:
            self.log(f"\n📤 Upload de {video_name} sur YouTube...")
            
            # Extraire le numéro d'épisode du nom
            import re
            episode_match = re.search(r'Episode-(\d+)', video_name)
            episode_num = episode_match.group(1) if episode_match else "1"
            
            # Créer les métadonnées
            metadata = self.youtube_uploader.create_shorts_metadata(video_name, episode_num)
            
            # Upload
            video_id = self.youtube_uploader.upload_video(
                video_path,
                metadata['title'],
                metadata['description'],
                metadata['tags'],
                privacy_status='public'
            )
            
            if video_id:
                self.log(f"✅ Vidéo uploadée sur YouTube!")
                self.log(f"🔗 https://www.youtube.com/watch?v={video_id}")
            else:
                self.log("❌ Échec de l'upload YouTube")
                
        except Exception as e:
            self.log(f"❌ Erreur upload YouTube: {str(e)}")


def main():
    """Point d'entrée de l'application"""
    root = tk.Tk()
    app = VideoCreatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
