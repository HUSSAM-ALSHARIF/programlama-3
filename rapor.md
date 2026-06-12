# MovieGraphPy - Proje Raporu

**Ders:** Programlama Lab 1  
**Üniversite:** Kocaeli Sağlık ve Teknoloji Üniversitesi  
**Proje:** 3. Ödev - Neo4j Film Veritabanı Uygulaması  
**Tarih:** Ocak 2026

---

## 1. Proje Amacı

Bu proje, Python programlama dili kullanılarak Neo4j graf veritabanına bağlanmayı ve film verileri üzerinde çeşitli sorgulama işlemleri yapmayı amaçlamaktadır.

## 2. Kullanılan Teknolojiler

| Kategori | Teknoloji | Açıklama |
|----------|-----------|----------|
| Programlama Dili | Python 3.x | Ana geliştirme dili |
| Veritabanı | Neo4j | Graf veritabanı |
| Kütüphane | neo4j | Resmi Python driver |
| Sorgu Dili | Cypher | Neo4j sorgu dili |

## 3. Proje Yapısı

| Dosya/Klasör | Açıklama |
|--------------|----------|
| main.py | Ana uygulama ve CLI menü |
| db.py | Veritabanı işlemleri |
| exports/ | JSON çıktı klasörü |
| exports/graph.json | Export edilen graf verisi |
| requirements.txt | Python bağımlılıkları |

### 3.1 Mimari Tasarım ve Veri Akış Diyagramı (DFD)

```mermaid
flowchart LR
    subgraph Kullanıcı
        U[Kullanıcı]
    end
    
    subgraph "MovieGraphPy Uygulaması"
        M[main.py\nMenü Katmanı]
        D[db.py\nVeri Katmanı]
    end
    
    subgraph "Dış Sistemler"
        N[(Neo4j\nVeritabanı)]
        F[exports/\ngraph.json]
    end
    
    U -->|1. Arama kelimesi| M
    M -->|2. Sorgu isteği| D
    D -->|3. Cypher sorgusu| N
    N -->|4. Sonuç verisi| D
    D -->|5. İşlenmiş veri| M
    M -->|6. Ekran çıktısı| U
    D -->|7. JSON export| F
```

**Veri Akışı Açıklaması:**

| Adım | Kaynak | Hedef | Veri |
|------|--------|-------|------|
| 1 | Kullanıcı | main.py | Arama kelimesi / Menü seçimi |
| 2 | main.py | db.py | Sorgu parametreleri |
| 3 | db.py | Neo4j | Cypher sorgusu |
| 4 | Neo4j | db.py | Film/Oyuncu verileri |
| 5 | db.py | main.py | İşlenmiş sonuç listesi |
| 6 | main.py | Kullanıcı | Formatlanmış ekran çıktısı |
| 7 | db.py | graph.json | Graf verisi (nodes + relationships) |

## 4. Use Case Diyagramı

```plantuml
@startuml
left to right direction
skinparam packageStyle rectangle

actor Kullanıcı as user
database "Neo4j" as db

rectangle MovieGraphPy {
    usecase "Film Ara" as UC1
    usecase "Film Detayı Göster" as UC2
    usecase "graph.json Oluştur" as UC3
    usecase "Veritabanı Sorgula" as UC4
}

user --> UC1
user --> UC2
user --> UC3

UC1 ..> UC4 : <<include>>
UC2 ..> UC4 : <<include>>
UC3 ..> UC4 : <<include>>

UC4 --> db
@enduml
```

**Alternatif - Mermaid ile:**

```mermaid
graph LR
    subgraph Sistem[MovieGraphPy]
        UC1([Film Ara])
        UC2([Film Detayı Göster])
        UC3([graph.json Oluştur])
        UC4([Veritabanı Sorgula])
    end
    
    User((Kullanıcı))
    DB[(Neo4j)]
    
    User --> UC1
    User --> UC2
    User --> UC3
    
    UC1 -.include.-> UC4
    UC2 -.include.-> UC4
    UC3 -.include.-> UC4
    
    UC4 --> DB
```

### Use Case Açıklamaları

| Use Case | Açıklama |
|----------|----------|
| Film Ara | Kullanıcı kelime girerek film arar |
| Film Detayı Göster | Seçilen filmin detaylarını görüntüler |
| graph.json Oluştur | Seçilen filmin graf verisini JSON olarak export eder |
| Veritabanı Sorgula | Neo4j'ye Cypher sorgusu gönderir (dahili) |

---

## 5. Component Diyagramı

```mermaid
flowchart TB
    subgraph main.py
        BM[BaseMenu\nABC]
        MM[MovieMenu]
        BM --> MM
    end
    
    subgraph db.py
        BD[BaseDatabase\nABC]
        MD[MovieDatabase]
        BD --> MD
    end
    
    subgraph Neo4j
        Movies[(Movies Dataset)]
        Movies --- Movie[Movie]
        Movies --- Person[Person]
        Movies --- ACTED_IN[ACTED_IN]
        Movies --- DIRECTED[DIRECTED]
    end
    
    subgraph exports
        JSON[graph.json]
    end
    
    MM -->|uses| MD
    MD -->|bolt://| Movies
    MD -->|writes| JSON
```

### Sınıf Diyagramı

```mermaid
classDiagram
    class BaseDatabase {
        <<abstract>>
        +driver
        +_connect()
        +close()
        +_run_query()
        +search()*
        +get_details()*
    }
    
    class MovieDatabase {
        +search(keyword)
        +get_details(title)
        +export_graph_json(title)
        +save_graph_json(title)
    }
    
    class BaseMenu {
        <<abstract>>
        +title
        +running
        +print_menu()
        +get_input()
        +run()
        +quit()
        +get_menu_options()*
    }
    
    class MovieMenu {
        +db
        +movies
        +selected_movie
        +get_menu_options()
        +search_movies()
        +show_details()
        +export_graph()
    }
    
    BaseDatabase <|-- MovieDatabase
    BaseMenu <|-- MovieMenu
    MovieMenu --> MovieDatabase : uses
```

---

## 6. Sınıf Yapısı (OOP)

Projede nesne yönelimli programlama (OOP) ve kalıtım (inheritance) kullanılmıştır.

### 6.1 Veritabanı Katmanı (db.py)

```
BaseDatabase (ABC)          <- Soyut temel sınıf
    │
    └── MovieDatabase       <- Film işlemleri
```

**BaseDatabase:** Veritabanı bağlantısı, sorgu çalıştırma gibi ortak işlemleri içerir.  
**MovieDatabase:** Film arama, detay getirme ve JSON export işlemlerini gerçekleştirir.

### 6.2 Menü Katmanı (main.py)

```
BaseMenu (ABC)              <- Soyut temel sınıf
    │
    └── MovieMenu           <- Film menüsü
```

**BaseMenu:** Menü yazdırma, kullanıcı girişi alma, ana döngü gibi ortak işlemleri içerir.  
**MovieMenu:** Film arama, detay gösterme ve export işlemlerini yönetir.

## 7. Uygulama Özellikleri

### 7.1 Film Arama
- Kullanıcıdan alınan kelimeye göre film başlıklarında arama yapar
- Sonuçları numaralı liste olarak gösterir

### 7.2 Film Detayı Gösterme
- Seçilen filmin adı, yılı, sloganı
- Yönetmen(ler)
- En az 5 oyuncu

### 7.3 Graf JSON Export
- Seçilen filmi, oyuncuları ve yönetmenleri içeren graf yapısı
- ACTED_IN ve DIRECTED ilişkileri
- exports/graph.json dosyasına kaydedilir

## 8. Hata Yönetimi

Program aşağıdaki hata durumlarını yönetir:

| Hata Durumu | Çözüm Yöntemi | Kod Örneği |
|-------------|---------------|------------|
| Boş arama | Input kontrolü | `if not keyword.strip(): return []` |
| Geçersiz numara | isdigit() ve range kontrolü | `if not choice.isdigit() or index >= len(movies)` |
| Film bulunamadı | Boş liste kontrolü | `if not movies: print("Sonuç bulunamadı")` |
| Bağlantı hatası | try-except bloğu | `except Exception as e: raise ConnectionError(...)` |

**Hata Yakalama Yapısı:**

```python
# Veritabanı bağlantı hatası yönetimi
try:
    self.driver = GraphDatabase.driver(uri, auth=(user, password))
    self.driver.verify_connectivity()
except Exception as e:
    raise ConnectionError(f"Veritabanına bağlanılamadı: {e}")

# Kullanıcı girişi hata yönetimi
try:
    choice = self.get_input("Film numarası girin: ")
    if not choice.isdigit():
        print("Hata: Geçerli bir numara girin!")
        return
except Exception as e:
    print(f"Hata: {e}")
```

---

## 9. Görev Dağılımı

### 9.1 Geliştirme Süreci

| Görev | Sorumlu | Açıklama |
|-------|---------|----------|
| Proje tasarımı | [İsim] | Mimari yapı ve sınıf tasarımı |
| db.py geliştirme | [İsim] | Veritabanı katmanı kodlaması |
| main.py geliştirme | [İsim] | Menü ve kullanıcı arayüzü |
| Test ve debug | [İsim] | Fonksiyonel testler |
| Rapor hazırlama | [İsim] | Dokümantasyon |

### 9.2 Rapor Hazırlama Süreci

| Bölüm | Sorumlu |
|-------|---------|
| Teknik dokümantasyon | [İsim] |
| Diyagramlar | [İsim] |
| Test sonuçları | [İsim] |

---

## 10. Karşılaşılan Zorluklar ve Çözümler

| Zorluk | Açıklama | Çözüm |
|--------|----------|-------|
| Neo4j bağlantı hatası | İlk çalıştırmada "Connection refused" hatası | Neo4j Desktop'ta veritabanının "Running" durumda olduğu kontrol edildi |
| Movies dataset eksik | "Label Movie does not exist" uyarısı | Neo4j Browser'da `:play movies` komutu ile dataset yüklendi |
| Cypher sorgu yapısı | OPTIONAL MATCH kullanımı | Yönetmen veya oyuncu olmayan filmler için NULL değer yönetimi eklendi |
| JSON encoding | Türkçe karakter sorunu | `ensure_ascii=False` parametresi eklendi |
| Şifre yönetimi | Hardcoded şifre güvenlik riski | Şifre değişkeni dosya başında tanımlandı, kullanıcı uyarısı eklendi |

---

## 11. Proje İsterlerine Göre Değerlendirme

| İster | Durum | Açıklama |
|-------|-------|----------|
| Neo4j bağlantısı | ✅ Tamamlandı | bolt:// protokolü ile bağlantı |
| Film arama | ✅ Tamamlandı | Kelime bazlı arama |
| Film detayı (5+ oyuncu) | ✅ Tamamlandı | En az 5 oyuncu gösterimi |
| graph.json export | ✅ Tamamlandı | nodes + relationships formatı |
| Hata yönetimi | ✅ Tamamlandı | try-except blokları |
| CLI menü | ✅ Tamamlandı | 4 seçenekli menü |

**Proje isterlerinin tamamı başarıyla gerçekleştirilmiştir.**

---

## 12. Test ve Doğrulama

### 12.1 Test Senaryoları

| Test No | Senaryo | Beklenen Sonuç | Gerçek Sonuç | Durum |
|---------|---------|----------------|--------------|-------|
| T1 | Neo4j bağlantısı | "Bağlantı başarılı!" | Bağlantı başarılı! | ✅ Başarılı |
| T2 | "Matrix" araması | Film listesi | 3 film bulundu | ✅ Başarılı |
| T3 | Boş arama | Hata mesajı | "Boş arama yapılamaz!" | ✅ Başarılı |
| T4 | Geçersiz numara (abc) | Hata mesajı | "Geçerli bir numara girin!" | ✅ Başarılı |
| T5 | Geçersiz numara (99) | Hata mesajı | "Geçersiz numara!" | ✅ Başarılı |
| T6 | Film detayı göster | Detay bilgileri | Başlık, yıl, slogan, yönetmen, 5 oyuncu | ✅ Başarılı |
| T7 | JSON export | graph.json oluşturma | Dosya oluşturuldu | ✅ Başarılı |
| T8 | Bağlantı kopuk iken çalıştırma | Hata mesajı | "Veritabanına bağlanılamadı" | ✅ Başarılı |

### 12.2 Örnek Test Çıktısı

```
Neo4j'ye bağlanılıyor...
Bağlantı başarılı!

========================================
       MovieGraphPy - Ana Menü
========================================
1. Film Ara
2. Film Detayı Göster
3. graph.json Oluştur
4. Çıkış
========================================
Seçiminiz: 1

Arama kelimesi girin: Matrix

'Matrix' için 3 sonuç bulundu:

  1. The Matrix Reloaded (2003)
  2. The Matrix Revolutions (2003)
  3. The Matrix (1999)

Seçiminiz: 2

Film numarası girin: 3

----------------------------------------
Film: The Matrix
Yıl: 1999
Slogan: Welcome to the Real World
Yönetmen(ler): Lilly Wachowski, Lana Wachowski
Oyuncular: Keanu Reeves, Carrie-Anne Moss, Laurence Fishburne, Hugo Weaving, Emil Eifrem
----------------------------------------
```

### 12.3 Test Sonuç Özeti

- **Toplam Test:** 8
- **Başarılı:** 8
- **Başarısız:** 0
- **Başarı Oranı:** %100

---

## 13. Örnek JSON Çıktısı (graph.json)

```json
{
  "nodes": [
    {
      "id": "movie_The Matrix",
      "label": "Movie",
      "properties": {
        "title": "The Matrix",
        "released": 1999,
        "tagline": "Welcome to the Real World"
      }
    },
    {
      "id": "person_Keanu Reeves",
      "label": "Person",
      "properties": {"name": "Keanu Reeves"}
    },
    {
      "id": "person_Carrie-Anne Moss",
      "label": "Person",
      "properties": {"name": "Carrie-Anne Moss"}
    }
  ],
  "relationships": [
    {
      "from": "person_Keanu Reeves",
      "to": "movie_The Matrix",
      "type": "ACTED_IN"
    },
    {
      "from": "person_Lana Wachowski",
      "to": "movie_The Matrix",
      "type": "DIRECTED"
    }
  ]
}
```

---

## 14. Kurulum ve Çalıştırma

### Gereksinimler
```bash
pip install neo4j
```

### Neo4j Bağlantı Ayarları
```python
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "şifreniz"
```

### Çalıştırma
```bash
python main.py
```

---

## 15. GitHub Bağlantısı

**Proje Deposu:** [GitHub linkinizi buraya ekleyin]

---

## 16. Sonuç

Bu projede Neo4j graf veritabanı ile Python entegrasyonu başarıyla gerçekleştirilmiştir. Nesne yönelimli programlama prensipleri ve kalıtım yapısı kullanılarak modüler ve genişletilebilir bir uygulama geliştirilmiştir. Tüm proje isterleri karşılanmış ve kapsamlı hata yönetimi uygulanmıştır.

---

**Hazırlayan:** [İsim Soyisim]  
**Öğrenci No:** [Numara]
