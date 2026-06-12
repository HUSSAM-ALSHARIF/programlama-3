# -*- coding: utf-8 -*-
from abc import ABC, abstractmethod
from db import MovieDatabase

# Neo4j bağlantı bilgileri - kendi ayarlarınıza göre değiştirin
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "hussam123321"  # Kendi şifrenizi girin


class BaseMenu(ABC):
    """CLI menü için temel sınıf"""
    
    def __init__(self, title):
        self.title = title
        self.running = True
    
    @abstractmethod
    def get_menu_options(self):
        """Menü seçeneklerini döndür - dict {numara: (açıklama, fonksiyon)}"""
        pass
    
    def print_menu(self):
        print("\n" + "=" * 40)
        print(f"       {self.title}")
        print("=" * 40)
        for key, (desc, _) in self.get_menu_options().items():
            print(f"{key}. {desc}")
        print("=" * 40)
    
    def get_input(self, prompt):
        """Kullanıcıdan input al"""
        return input(prompt).strip()
    
    def run(self):
        """Ana menü döngüsü"""
        while self.running:
            self.print_menu()
            choice = self.get_input("Seçiminiz: ")
            options = self.get_menu_options()
            
            if choice in options:
                _, action = options[choice]
                action()
            else:
                print("Geçersiz seçim!")
    
    def quit(self):
        """Programdan çık"""
        self.running = False
        print("\nGüle güle!")


class MovieMenu(BaseMenu):
    """Film uygulaması menüsü"""
    
    def __init__(self, db):
        super().__init__("MovieGraphPy - Ana Menü")
        self.db = db
        self.movies = []
        self.selected_movie = None
    
    def get_menu_options(self):
        return {
            "1": ("Film Ara", self.search_movies),
            "2": ("Film Detayı Göster", self.show_details),
            "3": ("graph.json Oluştur", self.export_graph),
            "4": ("Çıkış", self.quit)
        }
    
    def search_movies(self):
        keyword = self.get_input("\nArama kelimesi girin: ")
        if not keyword:
            print("Hata: Boş arama yapılamaz!")
            return
        
        try:
            self.movies = self.db.search(keyword)
            self.selected_movie = None
            
            if not self.movies:
                print(f"'{keyword}' için sonuç bulunamadı.")
                return
            
            print(f"\n'{keyword}' için {len(self.movies)} sonuç bulundu:\n")
            for i, movie in enumerate(self.movies, 1):
                year = movie['year'] if movie['year'] else "?"
                print(f"  {i}. {movie['title']} ({year})")
        except Exception as e:
            print(f"Hata: {e}")
    
    def show_details(self):
        if not self.movies:
            print("Önce film araması yapın!")
            return
        
        try:
            choice = self.get_input("\nFilm numarası girin: ")
            if not choice.isdigit():
                print("Hata: Geçerli bir numara girin!")
                return
            
            index = int(choice) - 1
            if index < 0 or index >= len(self.movies):
                print("Hata: Geçersiz numara!")
                return
            
            title = self.movies[index]["title"]
            details = self.db.get_details(title)
            
            if not details:
                print("Film detayları bulunamadı!")
                return
            
            self.selected_movie = title
            print("\n" + "-" * 40)
            print(f"Film: {details['title']}")
            print(f"Yıl: {details['year'] or 'Bilinmiyor'}")
            print(f"Slogan: {details['tagline'] or 'Yok'}")
            print(f"Yönetmen(ler): {', '.join(details['directors']) or 'Bilinmiyor'}")
            print(f"Oyuncular: {', '.join(details['actors']) or 'Bilinmiyor'}")
            print("-" * 40)
        except Exception as e:
            print(f"Hata: {e}")
    
    def export_graph(self):
        if not self.selected_movie:
            print("Önce bir film seçin (Detay Göster ile)!")
            return
        
        try:
            if self.db.save_graph_json(self.selected_movie):
                print(f"\n'{self.selected_movie}' için graph.json oluşturuldu!")
                print("Dosya: exports/graph.json")
            else:
                print("Graf oluşturulamadı!")
        except Exception as e:
            print(f"Hata: {e}")


def main():
    print("\nNeo4j'ye bağlanılıyor...")
    try:
        db = MovieDatabase(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
        print("Bağlantı başarılı!")
    except Exception as e:
        print(f"Bağlantı hatası: {e}")
        print("\nLütfen Neo4j'nin çalıştığından emin olun.")
        return
    
    try:
        menu = MovieMenu(db)
        menu.run()
    finally:
        db.close()


if __name__ == "__main__":
    main()
